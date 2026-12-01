# LedgerGuard AI

### Intelligent Financial Document Auditing & Compliance Platform

LedgerGuard AI is a hybrid AI-powered financial auditing platform designed to assist accounts payable teams in identifying invoice discrepancies, duplicate submissions, procurement violations and unusual financial patterns before payment.

## Business Problem

Manual invoice verification is time-consuming and vulnerable to human error. Organizations must reconcile financial calculations, vendor records, purchase orders, goods receipts and internal policies before processing payments.

LedgerGuard AI combines document intelligence, deterministic financial validation, machine learning and human review in a unified auditing workflow.

## Core Features

- Digital and scanned PDF invoice processing using OCR.
- Local LLM-powered structured information extraction.
- Source-based extraction verification.
- Deterministic financial calculation validation.
- Vendor verification and duplicate invoice detection.
- Three-way matching between invoices, purchase orders and goods receipts.
- Isolation Forest anomaly detection.
- Semantic policy retrieval with rule-based compliance decisions.
- Explainable financial risk scoring from 0 to 100.
- Financial exposure calculation with duplicate exclusion.
- Human review, escalation and persistent review history.
- AI-generated advisory audit narratives.
- Interactive financial analytics dashboard.

## Architecture

React Dashboard → FastAPI → Document Processing → Structured LLM Extraction → Financial Validation → PostgreSQL Reconciliation → Machine Learning and Policy Intelligence → Explainable Risk Assessment → Human Review

## Technology Stack

**Frontend:** React, Vite, Tailwind CSS, Recharts, Axios, React Router.

**Backend:** Python, FastAPI, Pydantic, SQLAlchemy, PostgreSQL.

**Document Intelligence:** PyMuPDF, Tesseract OCR, OpenCV.

**Artificial Intelligence:** Ollama, Qwen2.5:3b, Sentence Transformers, MiniLM, Isolation Forest.

**Engineering:** pytest, Git, REST APIs.

## Engineering Approach

LedgerGuard AI uses deterministic services for financial calculations and compliance decisions rather than relying exclusively on generative AI.

Machine learning identifies unusual patterns, semantic retrieval provides relevant policy context, and local language models assist with document extraction and audit explanations.

Final review decisions remain under human control.

## Verified Development Results

- 106 passing automated backend tests at the Day 7 milestone.
- Six functional frontend screens.
- Nine PostgreSQL database tables.
- Successful production frontend build.
- Successful ESLint verification.
- Verified human review escalation and dashboard state updates.
- Demonstrated duplicate-aware arithmetic exposure calculation.

## AI Evaluation

The project includes synthetic evaluation scenarios for structured invoice extraction, policy retrieval and anomaly detection.

Evaluation metrics include field-level extraction accuracy, exact invoice accuracy, retrieval hit rate, mean reciprocal rank, precision, recall and F1 score.

Final measured results will be added after evaluation.

## Local Development

Create and activate a Python virtual environment, install the backend requirements, configure PostgreSQL and Ollama, and seed the development database.

Start the backend:

```bash
python -m uvicorn api.app:app --reload --port 8000
```

Start the frontend:

```bash
cd frontend
npm install
npm run dev
```

## Limitations

LedgerGuard AI is a portfolio-oriented prototype evaluated using synthetic financial documents and historical data.

It does not authorize payments, establish fraud, or replace professional financial auditing. Production deployment would require additional authentication, authorization, representative datasets, security testing and operational controls.

## Author

Developed as an AI engineering portfolio project demonstrating hybrid AI architecture, document intelligence, machine learning, financial reasoning and full-stack software engineering.
