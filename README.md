# Requirements-to-Solution AI

A domain-specific RAG application that converts natural-language customer
requirements into NI / Endaq product recommendations, with supporting
evidence, confidence scores, and comparison tables.

This repo is a **fully working scaffold**: the FastAPI backend and React
frontend run end-to-end today against a small mock NI/Endaq knowledge base
that follows the exact same schema the real pipeline will use. Swap three
modules (scraper, embeddings, vector DB) to go from mock to production —
no API contract changes required.

## What's real vs. mocked

| Layer | Status | File |
|---|---|---|
| FastAPI backend, routes, schemas | ✅ Real, working | `backend/app/` |
| React frontend (chat, evidence panel, comparison, analytics) | ✅ Real, working | `frontend/src/` |
| Query rewriting (intent extraction) | ✅ Real (rule-based), swappable for LLM | `backend/app/rag/query_rewriting.py` |
| Hybrid retrieval + rerank | ✅ Real (keyword/overlap scoring), swappable for Qdrant+Voyage+cross-encoder | `backend/app/rag/retrieval.py` |
| Recommendation engine + comparison tables | ✅ Real logic | `backend/app/recommender/engine.py` |
| Knowledge base (NI/Endaq products) | 🟡 Mock data, real schema | `backend/app/vector_db/mock_knowledge_base.py` |
| Web scraping (Firecrawl) | ⬜ Not implemented — see below | `backend/app/scraper/` |
| Vector DB (Qdrant) | ⬜ Not implemented — see below | `backend/app/vector_db/` |
| Auth (JWT/RBAC) | ⬜ Not implemented | — |
| CI/CD | ⬜ Not implemented | — |

**Why mocked:** live scraping of ni.com/endaq.com and real Qdrant/Voyage/
Firecrawl/LLM calls require API keys, infra provisioning, and (for
scraping) a ToS/robots.txt review that only you can authorize. Everything
downstream of those services is built against their real interfaces so
swapping them in is additive, not a rewrite.

## Quickstart

### Backend
```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### Frontend
```bash
cd frontend
npm install
npm run dev
```
App: http://localhost:5173 (proxies `/api` to `localhost:8000`)

### Docker (both services)
```bash
docker-compose up --build
```

## Try it
POST to `/api/v1/chat`:
```json
{"message": "I need a vibration monitoring solution for industrial machinery in high-temperature environments with real-time data acquisition and predictive maintenance support."}
```
Returns structured JSON: query analysis, primary + alternative product
recommendations with confidence scores and reasoning, a comparison table,
and the retrieved evidence chunks with source URLs.

## Path to production

1. **Scraper** (`backend/app/scraper/firecrawl_scraper.py` — to be created):
   call Firecrawl on ni.com / endaq.com product, KB, and datasheet pages.
   Respect `robots.txt` and confirm scraping is permitted under each site's
   ToS before running at scale. Emit chunks matching `DocumentMetadata`.
2. **Embeddings**: embed chunks with Voyage AI (`voyage-large-2`), upsert
   into Qdrant with the metadata filter on `snapshot_date`.
3. **Vector DB**: implement `backend/app/vector_db/qdrant_client.py`
   exposing the same `retrieve()` signature as the current mock, then flip
   `USE_MOCK_VECTOR_DB=False` in `.env`.
4. **Reranker**: replace the placeholder scorer in `rerank()` with a
   cross-encoder (e.g. `sentence-transformers/cross-encoder/ms-marco-MiniLM`).
5. **LLM**: replace rule-based `analyze_query()` with a Claude/GPT call
   for richer intent extraction; flip `USE_MOCK_LLM=False`.
6. **Auth**: add JWT issuing/verification middleware in `app/core/`.
7. **CI/CD**: add a GitHub Actions workflow running `pytest` + `npm run build`
   on push, then deploy via the existing Dockerfiles.

## Project structure
```
requirements_to_solution_ai/
├── backend/
│   ├── app/
│   │   ├── api/routes.py         # /chat, /analytics endpoints
│   │   ├── core/config.py        # settings, feature flags
│   │   ├── models/schemas.py     # Pydantic schemas (shared contract)
│   │   ├── rag/                  # query rewriting + hybrid retrieval/rerank
│   │   ├── recommender/engine.py # recommendation + comparison logic
│   │   ├── vector_db/            # mock KB now, Qdrant client later
│   │   └── main.py
│   ├── tests/test_api.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/client.js
│   │   ├── components/           # Sidebar, ProductCard, EvidencePanel
│   │   ├── pages/                # ChatWorkspace, ComparisonDashboard, AnalyticsDashboard
│   │   └── styles/global.css     # dark enterprise theme (#F5B301 / #111827)
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yml
```

## Tests
```bash
cd backend && python3 -m pytest tests/ -v
```
4/4 passing — health check, end-to-end recommendation, input validation,
analytics aggregation.
