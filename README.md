# ai_decision_system

Production-style FastAPI system with Agent Orchestration, RAG (ChromaDB), Postgres Analytics, and Explainable Predictive Scoring.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FastAPI App                          │
│  GET /health  POST /ingest  POST /predict  POST /chat       │
├──────────────┬──────────────┬──────────────────────────────┤
│ Agent Service│ Chroma RAG   │  SQL Service (allowlisted)   │
│ (orchestrator│ (ChromaDB)   │  Prediction Service (heurist)│
├──────────────┴──────────────┴──────────────────────────────┤
│              SQLAlchemy + Alembic + Postgres                │
├─────────────────────────────────────────────────────────────┤
│                  Data Pipeline                              │
│  generate_data → clean_data → feature_engineering → load   │
└─────────────────────────────────────────────────────────────┘
```

## Quickstart (Docker)

```bash
docker-compose up --build
```

Then ingest docs and seed data:
```bash
# Ingest documents into ChromaDB
curl -X POST http://localhost:8000/ingest

# Check health
curl http://localhost:8000/health
```

## Data Pipeline (Seed)

Run in order:
```bash
python data_pipeline/generate_data.py      # generates 1000 customers + 3000 tickets
python data_pipeline/clean_data.py         # cleans + validates
python data_pipeline/feature_engineering.py # builds ML features
python data_pipeline/load_to_db.py         # loads into Postgres
```

## API Endpoints

### GET /health
```bash
curl http://localhost:8000/health
```

### POST /ingest
```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{}'
```

### POST /predict
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1}'
```

### POST /chat
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user1", "message": "analyze churn risk for customer 42"}'
```

## Chat Response Schema

```json
{
  "answer": "string",
  "rationale": "string",
  "evidence": [
    {"source": "string", "doc_link": "string", "quote": "string", "doc_id": "string"}
  ],
  "actions_taken": ["string"],
  "confidence": 0.0,
  "warnings": ["string"]
}
```

## Agent Workflow (/chat)

1. **Safety checks** — blocks prompt injection and credential requests
2. **Intent classification** — keyword-based deterministic classifier
3. **Tool selection** — vector retrieval + SQL template + prediction scorer
4. **Execute tools** — ChromaDB RAG, allowlisted SQL, heuristic churn model
5. **Return strict JSON** — answer, rationale, evidence, confidence, warnings

## Safety Features

- ❌ Never executes raw user SQL — only allowlisted templates
- ❌ Blocks prompt injection patterns (`ignore rules`, `bypass`, etc.)
- ❌ Rejects requests for secrets/API keys/passwords
- ✅ All outputs follow strict Pydantic schema

## Run Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Local Dev (no Docker)

```bash
cp .env.example .env
# Edit .env with your Postgres URL
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Churn Model

Deterministic heuristic model — no ML training required:

| Signal              | Weight  |
|---------------------|---------|
| Excess tickets (>5) | +0.05 each |
| Negative sentiment  | up to +0.30 |
| Open ticket         | +0.15 each |
| Escalated ticket    | +0.25 each |
| Billing issue       | +0.20 each |
| Customer tenure     | -0.001/day |

Risk levels: **low** (<0.40) · **medium** (0.40–0.69) · **high** (≥0.70)
