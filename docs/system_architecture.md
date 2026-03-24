# System Architecture

TruthLens is a modular contradiction reasoning system.

## Pipeline

1. User Input (text or files)
2. NLP Extraction
3. Fact Structuring
4. Contradiction Detection
5. Reliability Scoring
6. Truth Report Generation

## Components

- app.extractor: sentence-to-fact extraction and normalization
- app.reasoner: contradiction logic and timeline reasoning
- app.scorer: statement and reliability scoring
- app.decision: final truth selection and verdict
- app.reports: report composition
- web: interactive dashboard and investigation view
