# Training Data Curation Bot

An asynchronous, modular ETL pipeline built in Python to ingest, validate, and transform multi-format documents (PDF, DOCX, CSV, HTML, JSON, TXT, Markdown, and live URLs) into structured JSONL datasets for LLM fine-tuning.

## Features
- **Unified Document Ingestion:** Automatically detects file types and routes sources to specialized async loaders (`PDFLoader`, `DocumentLoader`, `WebLoader`) using semaphore-controlled concurrency.
- **Strict Data Validation:** Enforces schema integrity and end-to-end lineage tracking across `Document`, `TextChunk`, `TrainingExample`, and `Dataset` models using Pydantic.
- **Automated Quality Scoring & Export:** Chunks text, generates task-specific training pairs (`QA_GENERATION`, `SUMMARIZATION`, `CLASSIFICATION`), evaluates output quality, and exports to `.jsonl` or `.json`.

## Tech Stack
- **Language:** Python 3.10+
- **Core Libraries:** `asyncio`, `Pydantic`, `PyMuPDF (fitz)`, `python-docx`, `BeautifulSoup4`, `HTTPX`

## Quick Start
1. Install dependencies:
   ```bash
   pip install -r requirements.txt