# StylAI

StylAI is an AI-powered personal stylist built for conversational shopping.  
Users describe the look they want, upload pieces they already own, and get curated product recommendations that actually work together as an outfit.

This project is designed to feel fast, visual, and collaborative: chat-first UX, real-time response streaming, and product cards with stylist notes.

## Why StylAI

Most shopping tools recommend items in isolation. StylAI focuses on **outfit cohesion**:

- Understands intent from natural language
- Searches across a large real-time product catalog
- Curates combinations that match vibe, occasion, and constraints (like budget)
- Supports follow-up edits like “keep the jeans, swap the top”

## Tech Stack

### Frontend

- **Next.js 14** + **TypeScript**
- Chat-first interface with inline image upload
- Real-time streaming UI over SSE
- Reusable product card components for recommendation rendering

### Backend

- **FastAPI** (Python)
- Async orchestration pipeline
- Parallel product search execution
- SSE streaming endpoint for progressive assistant output

### AI + Data

- **Ollama** for text tasks (intent parsing, follow-up handling, query generation, styling)
- **Vision-capable provider** (OpenAI GPT-4o or Anthropic Claude) for photo-based recommendations
- **Channel3 API** for product search (with mock fallback for local dev)

### Storage

- Local temp storage by default
- Optional **S3** support for uploaded images

## Core User Flows

1. **Text-Based Outfit Request**
   Example: “I want a top and jeans for a USC game.”
   - Parse intent and required items
   - Generate item-level search queries
   - Fetch candidate products from Channel3 in parallel
   - Curate final picks + stylist explanation
   - Stream response back to UI

2. **Photo Upload + Complementary Suggestions**
   Example: upload dress photo + “show me footwear for this”
   - Store image temporarily
   - Extract attributes (color, silhouette, formality, etc.) via vision model
   - Generate targeted product queries
   - Curate best matches and explain why they work

3. **Conversational Follow-Up**
   Example: “I like the jeans but can we try a different top?”
   - Maintains context across turns
   - Reuses accepted items
   - Regenerates only what needs to change

## Project Structure

```text
StylAI/
├── frontend/                    # Next.js + TypeScript app
│   ├── src/app/                 # App router pages + global styles
│   ├── src/components/          # Chat + product UI components
│   ├── src/lib/                 # API and SSE stream client
│   └── src/types/               # Shared frontend types
├── backend/                     # FastAPI app
│   ├── app/api/                 # Route handlers
│   ├── app/core/                # Settings/config
│   ├── app/models/              # Pydantic schemas
│   ├── app/providers/           # Ollama + vision providers
│   ├── app/services/            # Orchestrator, Channel3, storage
│   └── app/utils/               # SSE helper utilities
└── README.md
```

## Getting Started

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

Open [http://localhost:3000](http://localhost:3000)


## API Endpoints

- `POST /api/chat/stream`  
  Main chat orchestration endpoint (SSE stream).
- `POST /api/upload`  
  Upload image and return a temporary URL.
- `GET /health`  
  Health check.


## Roadmap

- Better outfit-level scoring/ranking
- Saved conversations and preference memory
- Merchant-level filtering and price alerts
- Stronger evaluation dataset for styling quality


