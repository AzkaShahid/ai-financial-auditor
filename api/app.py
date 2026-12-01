import json
import logging

from uuid import uuid4
from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Query
)
from schemas.review_schema import ReviewRequest

from services.review_service import (
    submit_review,
    get_review_history
)

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import select, text

from config import UPLOADS_DIR, MAX_PDF_SIZE_MB

from database.connection import (
    SessionLocal,
    initialize_database
)

from database.models import IntelligenceAssessment

from services.application_service import (
    process_invoice_document
)

from services.assessment_service import (
    serialize_assessment,
    ASSESSMENT_VERSION
)

from services.exposure_service import aggregate_exposure

from services.narrative_service import (
    generate_audit_narrative
)

from services.automation_service import (
    notify_high_risk
)


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):

    initialize_database()

    yield


app = FastAPI(
    title="AI Financial Document Auditor",
    description=(
        "Intelligent invoice validation, "
        "reconciliation and financial risk analysis."
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


@app.get("/")
def root():

    return {
        "application": "AI Financial Document Auditor",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
def health():

    try:

        with SessionLocal() as session:

            session.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable."
        )


@app.post("/api/audit")
def audit_invoice_document(
    file: UploadFile = File(...),
    confirmed_po_links: str = Form("{}")
):

    if not file.filename or not (
        file.filename.lower().endswith(".pdf")
    ):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    try:

        po_links = json.loads(
            confirmed_po_links
        )

        if not isinstance(po_links, dict):
            raise ValueError()

        if not all(
            isinstance(key, str)
            and isinstance(value, str)
            for key, value in po_links.items()
        ):
            raise ValueError()

    except (ValueError, TypeError):

        raise HTTPException(
            status_code=400,
            detail="Invalid purchase order mapping."
        )

    max_bytes = MAX_PDF_SIZE_MB * 1024 * 1024

    file_path = UPLOADS_DIR / (
        f"{uuid4().hex}.pdf"
    )

    try:

        header = file.file.read(5)

        if header != b"%PDF-":

            raise HTTPException(
                status_code=400,
                detail="Invalid PDF signature."
            )

        file.file.seek(0)

        size = 0

        with open(file_path, "wb") as output:

            while chunk := file.file.read(1024 * 1024):

                size += len(chunk)

                if size > max_bytes:

                    raise HTTPException(
                        status_code=413,
                        detail="PDF exceeds size limit."
                    )

                output.write(chunk)

        result = process_invoice_document(
            file_path,
            po_links
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Document audit failed")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

    finally:

        file.file.close()

        file_path.unlink(missing_ok=True)


@app.get("/api/assessments")
def list_assessments(
    risk_level: str | None = None,
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0)
):

    with SessionLocal() as session:

        statement = select(
            IntelligenceAssessment
        ).where(
            IntelligenceAssessment.assessment_version
            == ASSESSMENT_VERSION
        )

        if risk_level:

            statement = statement.where(
                IntelligenceAssessment.risk_level
                == risk_level
            )

        assessments = session.scalars(
            statement
            .order_by(IntelligenceAssessment.id.desc())
            .offset(offset)
            .limit(limit)
        ).all()

        return [
            serialize_assessment(assessment)
            for assessment in assessments
        ]


def get_assessment_or_404(session, assessment_id):

    assessment = session.get(
        IntelligenceAssessment,
        assessment_id
    )

    if assessment is None:

        raise HTTPException(
            status_code=404,
            detail="Assessment not found."
        )

    return assessment


@app.get("/api/assessments/{assessment_id}")
def get_assessment(assessment_id: int):

    with SessionLocal() as session:

        assessment = get_assessment_or_404(
            session,
            assessment_id
        )

        return serialize_assessment(
            assessment
        )


@app.get("/api/analytics/summary")
def analytics_summary():

    with SessionLocal() as session:

        assessments = session.scalars(
            select(IntelligenceAssessment).where(
                IntelligenceAssessment.assessment_version
                == ASSESSMENT_VERSION
            )
        ).all()

        distribution = {
            "Low": 0,
            "Medium": 0,
            "High": 0,
            "Critical": 0
        }

        for assessment in assessments:

            distribution[
                assessment.risk_level
            ] += 1

        reports = [
            assessment.report
            for assessment in assessments
        ]

        return {
            "total_assessments": len(assessments),

            "review_required": sum(
                assessment.status == "REVIEW_REQUIRED"
                for assessment in assessments
            ),

            "pending_reviews": sum(
                assessment.review_status == "PENDING"
                for assessment in assessments
            ),

            "duplicates": sum(
                report.get("is_duplicate", False)
                for report in reports
            ),

            "anomalies": sum(
                report.get(
                    "anomaly_detection", {}
                ).get("is_anomaly") is True
                for report in reports
            ),

            "risk_distribution": distribution,

            "financial_exposure": aggregate_exposure(
                reports
            ),

            "escalated_reviews": sum(
                assessment.review_status == "ESCALATED"
                for assessment in assessments
            ),

            "resolved_reviews": sum(
                assessment.review_status == "RESOLVED"
                for assessment in assessments
            ),

            "rejected_reviews": sum(
                assessment.review_status == "REJECTED"
                for assessment in assessments
            ),
        }


@app.post("/api/assessments/{assessment_id}/narrative")
def create_narrative(assessment_id: int):

    with SessionLocal() as session:

        assessment = get_assessment_or_404(
            session,
            assessment_id
        )

        report = assessment.report

    return generate_audit_narrative(report)


@app.post("/api/assessments/{assessment_id}/notify")
def send_notification(assessment_id: int):

    with SessionLocal() as session:

        assessment = get_assessment_or_404(
            session,
            assessment_id
        )

        report = serialize_assessment(
            assessment
        )

    return notify_high_risk(report)
@app.post("/api/assessments/{assessment_id}/review")
def review_assessment(
    assessment_id: int,
    request: ReviewRequest
):

    try:

        with SessionLocal.begin() as session:

            result = submit_review(
                session,
                assessment_id,
                request
            )

        return result

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@app.get("/api/assessments/{assessment_id}/reviews")
def review_history(assessment_id: int):

    with SessionLocal() as session:

        get_assessment_or_404(
            session,
            assessment_id
        )

        return get_review_history(
            session,
            assessment_id
        )