# LedgerGuard AI — Intelligent Financial Document Auditor

An enterprise-oriented AI-powered financial auditing platform that automates invoice processing, financial validation, anomaly detection, procurement compliance, and risk assessment.

LedgerGuard AI combines **Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), Machine Learning, OCR, deterministic financial reasoning, and workflow automation** to help finance teams identify potential financial discrepancies before payment.

## Key Features

- **Intelligent Document Processing:** Digital and scanned PDF processing, OCR, image preprocessing, and document classification.
- **LLM-Powered Extraction:** Structured financial data extraction using local LLMs, prompt engineering, Pydantic schemas, and source verification.
- **Financial Validation:** Automated verification of line items, subtotals, taxes, discounts, and invoice totals.
- **Three-Way Matching:** Reconciliation of invoices, purchase orders, and goods receipts.
- **Duplicate Detection:** Document hashing, fuzzy matching, vendor verification, and duplicate-aware financial exposure calculation.
- **Machine Learning:** Isolation Forest anomaly detection, feature engineering, and vendor-specific financial profiling.
- **RAG & Compliance:** Semantic search, vector embeddings, policy retrieval, and hybrid rule-based compliance assessment.
- **Explainable AI:** Risk scoring, transparent risk factors, and AI-generated audit narratives.
- **Human-in-the-Loop:** Review management, escalation, decision tracking, and persistent audit history.
- **Workflow Automation:** Webhook-based integration with n8n for high-risk invoice alerts.
- **Interactive Dashboard:** Financial analytics, risk visualization, document uploads, and audit management.

## Technology Stack

| Domain | Technologies |
|---|---|
| Programming | Python, JavaScript, HTML, CSS, SQL |
| Generative AI | Ollama, Qwen2.5:3b, Structured LLM Outputs |
| RAG & NLP | Sentence Transformers, MiniLM, Vector Embeddings, Cosine Similarity |
| Machine Learning | Scikit-learn, Isolation Forest, Pandas, NumPy, Joblib |
| Document Intelligence | Tesseract OCR, PyMuPDF, OpenCV, Pillow |
| Backend | FastAPI, REST APIs, Pydantic, Uvicorn, HTTPX |
| Database | PostgreSQL, SQLAlchemy ORM, Psycopg |
| Frontend | React.js, Vite, Tailwind CSS, Recharts, Axios, React Router |
| Automation | n8n, Webhooks, Event-Driven Integration |
| Reporting | ReportLab, PDF Generation |
| Deployment | Docker, Docker Compose, Nginx |
| Testing & Version Control | Pytest, ESLint, Git |

## System Architecture

```text
PDF Invoice
    ↓
Document Processing & OCR
    ↓
LLM Structured Extraction
    ↓
Source Verification & Financial Validation
    ↓
Vendor Verification & Three-Way Matching
    ↓
ML Anomaly Detection + RAG Policy Retrieval
    ↓
Explainable Risk Assessment
    ↓
Human Review & Workflow Automation
    ↓
Financial Dashboard & Audit Reports
```

## AI Engineering & Technical Skills

- Hybrid AI system architecture
- Retrieval-Augmented Generation (RAG)
- Prompt engineering and hallucination mitigation
- Structured LLM outputs and schema validation
- Semantic search and embedding-based retrieval
- Unsupervised machine learning
- Feature engineering and model evaluation
- Intelligent document processing
- Explainable AI (XAI)
- Human-in-the-loop AI workflows
- REST API development and integration
- Relational database design and transaction management
- Automated testing and containerization

## Evaluation & Quality Assurance

- Automated backend unit and integration testing
- LLM field-level and exact-match extraction evaluation
- RAG evaluation using Hit@K and Mean Reciprocal Rank (MRR)
- ML evaluation using precision, recall, F1-score, and confusion matrices
- Frontend production build and static code analysis

## Business Value

LedgerGuard AI demonstrates how hybrid AI systems can reduce manual auditing effort, identify potential overpayments, improve procurement compliance, and support transparent financial decision-making.

The platform prioritizes deterministic accuracy, explainability, data privacy, and human oversight over unrestricted AI decision-making.

## Project Status

Enterprise-oriented AI engineering portfolio prototype developed and evaluated using synthetic financial data. Designed for local AI inference and human-supervised financial auditing.
