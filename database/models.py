from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    String,
    Integer,
    Numeric,
    Boolean,
    ForeignKey,
    DateTime,
    JSON,
    UniqueConstraint
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from database.connection import Base


class Vendor(Base):

    __tablename__ = "vendors"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(255),
        unique=True
    )

    normalized_name: Mapped[str] = mapped_column(
        String(255),
        unique=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )


class PurchaseOrder(Base):

    __tablename__ = "purchase_orders"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    po_number: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )

    vendor_id: Mapped[int] = mapped_column(
        ForeignKey("vendors.id")
    )

    currency: Mapped[str] = mapped_column(
        String(3)
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="OPEN"
    )


class PurchaseOrderItem(Base):

    __tablename__ = "purchase_order_items"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id")
    )

    description: Mapped[str] = mapped_column(
        String(255)
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 4)
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(14, 2)
    )


class GoodsReceipt(Base):

    __tablename__ = "goods_receipts"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    po_item_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_order_items.id")
    )

    receipt_number: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )

    received_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 4)
    )


class Invoice(Base):

    __tablename__ = "invoices"

    __table_args__ = (
        UniqueConstraint(
            "vendor_id",
            "normalized_invoice_number",
            name="uq_vendor_invoice"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    vendor_id: Mapped[int] = mapped_column(
        ForeignKey("vendors.id")
    )

    invoice_number: Mapped[str] = mapped_column(
        String(100)
    )

    normalized_invoice_number: Mapped[str] = (
        mapped_column(String(100))
    )

    currency: Mapped[str] = mapped_column(
        String(3)
    )

    total: Mapped[Decimal] = mapped_column(
        Numeric(14, 2)
    )

    invoice_data: Mapped[dict] = mapped_column(
        JSON
    )

    payment_status: Mapped[str] = mapped_column(
        String(30),
        default="UNPAID"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class InvoiceOccurrence(Base):

    __tablename__ = "invoice_occurrences"

    __table_args__ = (
        UniqueConstraint(
            "file_hash",
            "source_index",
            name="uq_document_occurrence"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    invoice_id: Mapped[int | None] = mapped_column(
        ForeignKey("invoices.id"),
        nullable=True
    )

    file_name: Mapped[str] = mapped_column(
        String(255)
    )

    file_hash: Mapped[str] = mapped_column(
        String(64)
    )

    source_index: Mapped[int] = mapped_column(
        Integer
    )

    source_pages: Mapped[list] = mapped_column(
        JSON
    )


class AuditRecord(Base):

    __tablename__ = "audit_records"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    occurrence_id: Mapped[int] = mapped_column(
        ForeignKey("invoice_occurrences.id")
    )

    risk_level: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(50)
    )

    report: Mapped[dict] = mapped_column(
        JSON
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    
class IntelligenceAssessment(Base):

    __tablename__ = "intelligence_assessments"

    __table_args__ = (
        UniqueConstraint(
            "occurrence_id",
            "assessment_version",
            name="uq_occurrence_assessment_version"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    occurrence_id: Mapped[int] = mapped_column(
        ForeignKey("invoice_occurrences.id"),
        nullable=False
    )

    assessment_version: Mapped[str] = mapped_column(
        String(20),
        default="1.0"
    )

    risk_score: Mapped[int] = mapped_column(
        Integer
    )

    risk_level: Mapped[str] = mapped_column(
        String(30)
    )

    status: Mapped[str] = mapped_column(
        String(50)
    )

    review_status: Mapped[str] = mapped_column(
        String(30),
        default="PENDING"
    )

    report: Mapped[dict] = mapped_column(
        JSON
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    
class ReviewDecision(Base):

    __tablename__ = "review_decisions"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("intelligence_assessments.id"),
        nullable=False
    )

    reviewer: Mapped[str] = mapped_column(
        String(100)
    )

    decision: Mapped[str] = mapped_column(
        String(30)
    )

    previous_status: Mapped[str] = mapped_column(
        String(30)
    )

    comments: Mapped[str] = mapped_column(
        String(2000)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )