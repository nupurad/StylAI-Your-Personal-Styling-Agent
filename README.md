# StylAI

Full-stack scaffold for an AI personal stylist app.

## Monorepo Structure

- `frontend/`: Next.js + TypeScript chat UI
- `backend/`: FastAPI orchestration API

## Frontend Highlights

- Minimal conversational interface
- Inline photo upload in chat
- Product cards in message flow
- SSE stream consumption for token-by-token assistant updates

Key files:

- `frontend/src/app/page.tsx`: Chat screen and interaction logic
- `frontend/src/lib/api.ts`: Backend REST/SSE integration
- `frontend/src/components/ProductCard.tsx`: Product presentation

## Backend Highlights

- Single primary streaming endpoint: `POST /api/chat/stream`
- Upload endpoint: `POST /api/upload`
- Async orchestration pipeline:
  1. Intent/query generation (`OllamaProvider` for text flow)
  2. Parallel Channel3 search calls
  3. Styling/filtering pass (`OllamaProvider` or `VisionProvider`)
  4. SSE events streamed to frontend

Key files:

- `backend/app/services/orchestrator.py`: End-to-end flow control
- `backend/app/providers/ollama_provider.py`: Text intent + styling
- `backend/app/providers/vision_provider.py`: Image-aware analysis + styling
- `backend/app/services/channel3_client.py`: Product search adapter
- `backend/app/services/storage.py`: Local or S3 temp image storage

## Run Locally

### 1) Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Environment Variables

Backend vars are in `backend/.env.example` and include:

- Ollama: `ENABLE_OLLAMA`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL_TEXT`
- Vision provider: `VISION_PROVIDER`, `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`
- Channel3: `CHANNEL3_BASE_URL`, `CHANNEL3_SEARCH_PATH`, `CHANNEL3_API_KEY`
- Storage: `STORAGE_MODE` (`local` or `s3`) and S3 settings

Frontend vars:

- `NEXT_PUBLIC_BACKEND_URL`

## Notes

- Channel3 integration is implemented as an adapter with a mock fallback when API credentials are missing.
- Text flow works without Ollama by default (`ENABLE_OLLAMA=false`) using a local heuristic fallback.
- Vision flow is active when `image_url` is present in chat payload.
- Conversation history is passed through each request and used in model prompts.
