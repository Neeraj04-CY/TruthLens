# TruthLens - Truth Consistency Engine

TruthLens is an AI/NLP investigation platform for multi-document contradiction detection, reliability scoring, and explainable truth reporting.

## Description

TruthLens ingests narrative statements from text or uploaded files, converts them into structured facts, detects logical and semantic contradictions, computes trust/reliability scores, and produces an investigation-ready report.

## Features

- Text and file-based analysis (TXT, PDF, DOCX)
- Fact extraction with fallback coverage
- Attribute normalization and ontology mapping
- Contradiction detection across language, family, employment, financial, location, timeline, and logic
- Reliability scoring with weighted conflict penalties
- Most-likely-truth decision tracing
- Contradiction graph and conflict type summaries
- Suggested investigation questions
- Debug panel with extracted facts and detected conflicts

## System Architecture

Flow:

User Input -> NLP Extraction -> Fact Structuring -> Contradiction Detection -> Reliability Scoring -> Truth Report

Backend modules:

- app/extractor: extraction, attribute mapping, normalization adapters
- app/core: contradiction, scoring, decision, timeline wrappers
- app/routes: API route composition
- app/models: typed request/response models
- app/utils: parsing, logging, text helpers

Frontend modules:

- web/src/components: dashboard and report UI
- web/src/pages: landing, analyze, upload, report
- web/services/api.ts: API service adapter

## Technologies Used

- Python 3.11+
- FastAPI
- Pydantic
- React + TypeScript + Vite
- Tailwind CSS
- PyPDF2, python-docx
- pytest

## Repository Structure

- app/
- web/
- demo/
- tests/
- docs/
- requirements.txt
- docker-compose.yml

## How to Run Backend

Option 1 (shell script):

```bash
bash run_backend.sh
```

Option 2 (manual):

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

## How to Run Frontend

Option 1 (shell script):

```bash
bash run_frontend.sh
```

Option 2 (manual):

```bash
cd web
npm install
npm run dev
```

Frontend URL: http://127.0.0.1:5173 (or next available port)

## API Endpoints

- GET /demo-scenarios
- POST /analyze
- POST /analyze-files
- POST /report/preview

### Example analyze request

```json
{
  "text": "Arjun cannot speak English. Arjun is fluent in English."
}
```

### Example analyze-files response fields

- verdict
- reliability_score
- grouped_conflicts
- conflict_types_summary
- contradiction_graph
- document_stats
- suggested_questions
- truth_report

## Example Inputs

See demo files:

- demo/sample_contradictions.txt
- demo/financial_case.txt
- demo/employment_case.txt
- demo/family_case.txt
- demo/language_case.txt

## Screenshots

Add screenshots in this section for:

- Analyze dashboard
- Contradiction summary panel
- Report page
- Debug panel

## Tests

Run tests with:

```bash
pytest tests -q
```

Included tests:

- tests/test_extractor.py
- tests/test_contradictions.py
- tests/test_scoring.py

## Docker

Run backend + frontend with:

```bash
docker compose up --build
```

## Future Improvements

- Better entity resolution and coreference
- Graph database persistence for claims over time
- Source-level provenance confidence
- Fine-tuned contradiction classifiers
- CI/CD pipeline and release automation

## License

MIT License. See LICENSE.
