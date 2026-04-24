# AI Text Summarization Tool

A full-stack NLP learning project demonstrating **extractive** (TF-IDF + TextRank) and **abstractive** (HuggingFace DistilBART) summarization, built with **FastAPI** and **React**.

![Demo](https://img.shields.io/badge/status-ready-brightgreen) ![Python](https://img.shields.io/badge/python-3.10+-blue) ![React](https://img.shields.io/badge/react-18-61DAFB)

---

## Features

| Feature | Details |
|---|---|
| **Extractive** | TF-IDF sentence scoring + TextRank PageRank blended with length normalisation |
| **Abstractive** | DistilBART transformer with overlapping chunking for long documents |
| **Hybrid** | Extractive pre-pass → abstractive generation for large inputs |
| **PDF support** | `pdfminer.six` extraction with artefact cleanup |
| **Metrics** | Compression ratio, word counts, processing time, optional ROUGE scores |
| **Keywords** | TF-IDF bigram keyword extraction (+ optional spaCy NER) |
| **Dark UI** | React + Vite, Inter font, CSS custom properties |

---

## Architecture

```
NLP/
├── app/                    # FastAPI backend
│   ├── main.py             # App factory, startup, CORS
│   ├── core/               # Settings (pydantic-settings), logging
│   ├── schemas/            # Pydantic request/response models
│   ├── models/             # Singleton HuggingFace model loader
│   ├── utils/              # Preprocessor (NLTK), PDF extractor (pdfminer)
│   ├── services/           # extractive.py, abstractive.py, hybrid.py, keywords.py, metrics.py
│   ├── api/                # Route handlers: health, summarize, info
│   └── tests/              # pytest test suite
├── frontend/               # React + Vite frontend
│   ├── src/
│   │   ├── components/     # 10 reusable UI components
│   │   ├── pages/          # HomePage
│   │   ├── services/       # api.js (axios client)
│   │   └── styles/         # globals.css design system
│   ├── index.html
│   └── vite.config.js
├── requirements.txt
├── .env.example
├── Dockerfile
└── docker-compose.yml
```

---

## How the NLP Pipeline Works

### Preprocessing
Text goes through: **cleaning** → **sentence segmentation** (NLTK punkt) → **tokenization** → **stopword removal** → **lemmatization** (WordNet).

### Extractive Summarization
1. Build a **TF-IDF matrix** (sentence × term) using scikit-learn.
2. Score each sentence by **cosine similarity to the document centroid** (TF-IDF importance).
3. Run **TextRank PageRank** on the sentence-similarity graph.
4. **Blend** both scores (50/50) and apply **length normalisation** (penalise very short or very long sentences).
5. **Deduplicate** near-identical sentences (cosine sim > 0.85).
6. Return top-N sentences in **original document order**.

### Abstractive Summarization
1. **Chunk** long documents into overlapping 600-word windows.
2. Send each chunk through the **DistilBART pipeline** (`sshleifer/distilbart-cnn-12-6`).
3. Concatenate chunk summaries and optionally run a **second-pass** abstractive step.
4. Falls back gracefully if the model is unavailable.

### Hybrid Mode
- If input > 800 words: run extractive pre-pass to reduce to ~700 words, then run abstractive.
- If input ≤ 800 words: run abstractive directly, also return extractive key sentences.

---

## Quick Start (Local)

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Backend

```bash
# From d:\programs\API\NLP

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows

# Install dependencies
pip install -r requirements.txt

# Copy env file and review settings
copy .env.example .env

# Start the API server
uvicorn app.main:app --reload --port 8000
```

The first startup will:
- Download NLTK data (punkt, stopwords, wordnet) — ~5 seconds
- Download the DistilBART model from HuggingFace (~900 MB) — one-time only

API docs available at: **http://localhost:8000/docs**

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser.

### 3. Docker (Optional)

```bash
docker-compose up --build
```

Services start on ports **8000** (API) and **5173** (UI).

---

## Environment Variables (`.env`)

| Variable | Default | Description |
|---|---|---|
| `MODEL_NAME` | `sshleifer/distilbart-cnn-12-6` | HuggingFace model. Set to `none` for extractive-only. |
| `DEVICE` | `auto` | `auto` / `cpu` / `cuda` |
| `MAX_FILE_SIZE_MB` | `10` | Max upload size |
| `MIN_TEXT_WORDS` | `30` | Minimum input length |
| `MAX_TEXT_WORDS` | `15000` | Soft maximum input length |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Allowed frontend origins |

---

## API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Health check + model status |
| `/summarize/text` | POST | Summarize JSON text body |
| `/summarize/file` | POST | Summarize uploaded PDF/TXT |
| `/models` | GET | List modes and active model |
| `/examples` | GET | Sample texts for testing |
| `/feedback` | POST | Submit summary quality rating |

---

## Running Tests

```bash
# From d:\programs\API\NLP with venv active
pytest app/tests/ -v --tb=short
```

Test coverage includes:
- Health endpoint schema validation
- Valid extractive / keyword requests
- Empty input → 422 validation error
- Too-short text → 400 error
- Extractive unit tests (deduplication, sentence order, score ranking)
- Response schema completeness

---

## Limitations & Future Work

### Current Limitations
- Abstractive model requires ~900 MB download and is slow on CPU (~15–30 s/doc)
- Multi-column PDFs may have imperfect extraction
- No user authentication / rate limiting
- ROUGE scoring requires reference text (optional)
- No persistent storage for saved summaries

### Future Improvements
- [ ] Add `facebook/bart-large-cnn` option for higher quality (configurable)
- [ ] spaCy NER integration for named entity display
- [ ] ROUGE evaluation UI with reference text input
- [ ] Recent summaries history (localStorage or backend DB)
- [ ] Streaming API responses (SSE) for real-time progress
- [ ] Multi-language support via mBART
- [ ] Sentence importance heatmap visualization
- [ ] User authentication and summary history

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | FastAPI 0.111 |
| NLP preprocessing | NLTK 3.8 |
| Extractive scoring | scikit-learn 1.4 (TF-IDF) |
| Abstractive model | HuggingFace Transformers 4.41, DistilBART |
| PDF extraction | pdfminer.six |
| Metrics | rouge-score |
| Frontend | React 18 + Vite 5 |
| HTTP client | axios |
| Styling | Vanilla CSS (custom properties) |
| Containerisation | Docker + Docker Compose |
