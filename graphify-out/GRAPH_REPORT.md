# Graph Report - .  (2026-04-22)

## Corpus Check
- Corpus is ~10,050 words - fits in a single context window. You may not need a graph.

## Summary
- 209 nodes · 289 edges · 36 communities detected
- Extraction: 66% EXTRACTED · 34% INFERRED · 0% AMBIGUOUS · INFERRED: 97 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Core App & Configuration|Core App & Configuration]]
- [[_COMMUNITY_Summarization API Layer|Summarization API Layer]]
- [[_COMMUNITY_Extractive Scoring Pipeline|Extractive Scoring Pipeline]]
- [[_COMMUNITY_NLP Preprocessing & Keywords|NLP Preprocessing & Keywords]]
- [[_COMMUNITY_Metadata & Feedback Systems|Metadata & Feedback Systems]]
- [[_COMMUNITY_Abstractive & Hybrid Generation|Abstractive & Hybrid Generation]]
- [[_COMMUNITY_Summarization Test Suite|Summarization Test Suite]]
- [[_COMMUNITY_PDF Extraction Tools|PDF Extraction Tools]]
- [[_COMMUNITY_Frontend API Client|Frontend API Client]]
- [[_COMMUNITY_Evaluation Metrics|Evaluation Metrics]]
- [[_COMMUNITY_Project Documentation|Project Documentation]]
- [[_COMMUNITY_Test Config & Fixtures|Test Config & Fixtures]]
- [[_COMMUNITY_Health Verification Tests|Health Verification Tests]]
- [[_COMMUNITY_Metrics Display UI|Metrics Display UI]]
- [[_COMMUNITY_Text Input UI|Text Input UI]]
- [[_COMMUNITY_Home Page Layout|Home Page Layout]]
- [[_COMMUNITY_Root Application Wrapper|Root Application Wrapper]]
- [[_COMMUNITY_Clipboard Utility|Clipboard Utility]]
- [[_COMMUNITY_Export Utility|Export Utility]]
- [[_COMMUNITY_Error Feedback UI|Error Feedback UI]]
- [[_COMMUNITY_File Upload UI|File Upload UI]]
- [[_COMMUNITY_Async State Indicators|Async State Indicators]]
- [[_COMMUNITY_Model Selection UI|Model Selection UI]]
- [[_COMMUNITY_Summarization Options UI|Summarization Options UI]]
- [[_COMMUNITY_Summary Results Display|Summary Results Display]]
- [[_COMMUNITY_Package Core Init|Package Core Init]]
- [[_COMMUNITY_API Package Init|API Package Init]]
- [[_COMMUNITY_Config Package Init|Config Package Init]]
- [[_COMMUNITY_Models Package Init|Models Package Init]]
- [[_COMMUNITY_Schemas Package Init|Schemas Package Init]]
- [[_COMMUNITY_Services Package Init|Services Package Init]]
- [[_COMMUNITY_Test Package Init|Test Package Init]]
- [[_COMMUNITY_Utils Package Init|Utils Package Init]]
- [[_COMMUNITY_Build Tooling (Vite)|Build Tooling (Vite)]]
- [[_COMMUNITY_Frontend React Boot|Frontend React Boot]]
- [[_COMMUNITY_Internal Tooling Scripts|Internal Tooling Scripts]]

## God Nodes (most connected - your core abstractions)
1. `extractive_summarize()` - 15 edges
2. `FeedbackRequest` - 12 edges
3. `_run_summarization()` - 11 edges
4. `get_settings()` - 10 edges
5. `SummarizeResponse` - 9 edges
6. `SummaryMode` - 8 edges
7. `SummaryLength` - 8 edges
8. `SummarizeTextRequest` - 8 edges
9. `abstractive_summarize()` - 8 edges
10. `list_models()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `lifespan()` --calls--> `ensure_nltk_data()`  [INFERRED]
  app\main.py → app\utils\text_preprocessor.py
- `create_app()` --calls--> `get_settings()`  [INFERRED]
  app\main.py → app\core\config.py
- `app/api/health.py GET /health — service health check.` --uses--> `HealthResponse`  [INFERRED]
  app\api\health.py → app\schemas\response.py
- `Returns current service health and model status.` --uses--> `HealthResponse`  [INFERRED]
  app\api\health.py → app\schemas\response.py
- `list_models()` --calls--> `get_settings()`  [INFERRED]
  app\api\info.py → app\core\config.py

## Communities

### Community 0 - "Core App & Configuration"
Cohesion: 0.08
Nodes (24): BaseSettings, Config, get_settings(), app/core/config.py Application settings loaded from environment / .env file., Settings, health_check(), app/api/health.py GET /health — service health check., Returns current service health and model status. (+16 more)

### Community 1 - "Summarization API Layer"
Cohesion: 0.21
Nodes (20): Enum, FeedbackRequest, app/schemas/request.py Pydantic request models for all API endpoints., Request body for POST /summarize/text., Optional user feedback on a generated summary., SummarizeTextRequest, SummaryLength, SummaryMode (+12 more)

### Community 2 - "Extractive Scoring Pipeline"
Cohesion: 0.14
Nodes (19): _deduplicate(), extractive_summarize(), _length_penalty(), app/services/extractive.py  Extractive summarisation using TF-IDF sentence scori, Perform extractive summarisation on *text*.      Args:         text:          In, Score each sentence as its cosine similarity to the document centroid.     Highe, Run PageRank on the sentence similarity graph derived from the TF-IDF matrix., Mild length normalisation factor per sentence.     Very short (< 8 words) and ve (+11 more)

### Community 3 - "NLP Preprocessing & Keywords"
Cohesion: 0.14
Nodes (16): extract_entities(), extract_keywords_tfidf(), app/services/keywords.py  Keyword and named-entity extraction.   - TF-IDF top-K, Extract the most important keywords using TF-IDF scores on single words.     Wor, Extract named entities using spaCy (if installed).     Returns a deduplicated li, clean_text(), ensure_nltk_data(), preprocess() (+8 more)

### Community 4 - "Metadata & Feedback Systems"
Cohesion: 0.36
Nodes (14): BaseModel, get_examples(), list_models(), app/api/info.py GET /models  — list available summarisation modes and active mod, Store user feedback on summary quality.     Appends a JSON line to feedback_log., Returns available summarisation modes and the active transformer model., Returns three example texts of varying length for quick testing., submit_feedback() (+6 more)

### Community 5 - "Abstractive & Hybrid Generation"
Cohesion: 0.14
Nodes (14): abstractive_summarize(), app/services/abstractive.py  Abstractive summarisation using a HuggingFace seq2s, Split *text* into overlapping word-based chunks.     Each chunk has at most *max, Call the HuggingFace pipeline on a single text chunk.     Returns the generated, Generate an abstractive summary using a transformer model.      Args:         te, _summarize_chunk(), _word_chunks(), hybrid_summarize() (+6 more)

### Community 6 - "Summarization Test Suite"
Cohesion: 0.2
Nodes (1): app/tests/test_summarize_text.py Tests for POST /summarize/text endpoint.

### Community 7 - "PDF Extraction Tools"
Cohesion: 0.32
Nodes (7): _clean_pdf_text(), extract_text_from_pdf(), _is_valid_pdf(), app/utils/pdf_extractor.py  Safe PDF text extraction using pdfminer.six. Handles, Check the PDF magic bytes (%PDF-)., Extract and clean text from a PDF byte stream.      Args:         pdf_bytes: Raw, Post-process extracted PDF text to:     - Remove page number artifacts     - Re-

### Community 8 - "Frontend API Client"
Cohesion: 0.29
Nodes (0): 

### Community 9 - "Evaluation Metrics"
Cohesion: 0.4
Nodes (5): compute_metrics(), _compute_rouge(), app/services/metrics.py  Compute summary quality metrics:   - Compression ratio, Compute all available quality metrics for a summary.      Args:         original, Compute ROUGE-1, ROUGE-2, and ROUGE-L F1 scores.     Returns None if the rouge-s

### Community 10 - "Project Documentation"
Cohesion: 0.33
Nodes (6): NLP API Frontend UI, Extractive Summarization, NLP API Project, Punkt tokenizer fix for NLTK 3.8+, NLTK Library, punkt_tab resource

### Community 11 - "Test Config & Fixtures"
Cohesion: 0.5
Nodes (3): client(), app/tests/conftest.py Shared pytest fixtures for API testing., Create a TestClient for the FastAPI app.     The lifespan (NLTK download + model

### Community 12 - "Health Verification Tests"
Cohesion: 0.5
Nodes (1): app/tests/test_health.py Tests for GET /health endpoint.

### Community 13 - "Metrics Display UI"
Cohesion: 0.67
Nodes (0): 

### Community 14 - "Text Input UI"
Cohesion: 1.0
Nodes (2): countWords(), TextInputArea()

### Community 15 - "Home Page Layout"
Cohesion: 1.0
Nodes (2): HomePage(), wordCount()

### Community 16 - "Root Application Wrapper"
Cohesion: 1.0
Nodes (0): 

### Community 17 - "Clipboard Utility"
Cohesion: 1.0
Nodes (0): 

### Community 18 - "Export Utility"
Cohesion: 1.0
Nodes (0): 

### Community 19 - "Error Feedback UI"
Cohesion: 1.0
Nodes (0): 

### Community 20 - "File Upload UI"
Cohesion: 1.0
Nodes (0): 

### Community 21 - "Async State Indicators"
Cohesion: 1.0
Nodes (0): 

### Community 22 - "Model Selection UI"
Cohesion: 1.0
Nodes (0): 

### Community 23 - "Summarization Options UI"
Cohesion: 1.0
Nodes (0): 

### Community 24 - "Summary Results Display"
Cohesion: 1.0
Nodes (0): 

### Community 25 - "Package Core Init"
Cohesion: 1.0
Nodes (0): 

### Community 26 - "API Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 27 - "Config Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 28 - "Models Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 29 - "Schemas Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 30 - "Services Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 31 - "Test Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 32 - "Utils Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 33 - "Build Tooling (Vite)"
Cohesion: 1.0
Nodes (0): 

### Community 34 - "Frontend React Boot"
Cohesion: 1.0
Nodes (0): 

### Community 35 - "Internal Tooling Scripts"
Cohesion: 1.0
Nodes (0): 

## Knowledge Gaps
- **54 isolated node(s):** `app/main.py FastAPI application entry point.  Startup sequence:   1. Configure l`, `Application lifespan: warm up NLP resources on startup.`, `Config`, `app/core/config.py Application settings loaded from environment / .env file.`, `app/core/logging_config.py Structured logging setup.` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Root Application Wrapper`** (2 nodes): `App()`, `App.jsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Clipboard Utility`** (2 nodes): `CopyButton()`, `CopyButton.jsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Export Utility`** (2 nodes): `DownloadButton()`, `DownloadButton.jsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Error Feedback UI`** (2 nodes): `ErrorAlert()`, `ErrorAlert.jsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `File Upload UI`** (2 nodes): `FileUploader()`, `FileUploader.jsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Async State Indicators`** (2 nodes): `LoadingSpinner.jsx`, `LoadingSpinner()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Model Selection UI`** (2 nodes): `ModeSelector.jsx`, `ModeSelector()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Summarization Options UI`** (2 nodes): `SummaryOptions.jsx`, `SummaryOptions()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Summary Results Display`** (2 nodes): `SummaryOutputCard.jsx`, `SummaryOutputCard()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Package Core Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `API Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Config Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Models Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Schemas Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Services Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Test Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Utils Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Build Tooling (Vite)`** (1 nodes): `vite.config.js`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Frontend React Boot`** (1 nodes): `main.jsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Internal Tooling Scripts`** (1 nodes): `temp_detect.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_run_summarization()` connect `Summarization API Layer` to `Evaluation Metrics`, `Extractive Scoring Pipeline`, `NLP Preprocessing & Keywords`, `Abstractive & Hybrid Generation`?**
  _High betweenness centrality (0.181) - this node is a cross-community bridge._
- **Why does `extractive_summarize()` connect `Extractive Scoring Pipeline` to `Summarization API Layer`, `NLP Preprocessing & Keywords`, `Abstractive & Hybrid Generation`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Why does `get_settings()` connect `Core App & Configuration` to `Summarization API Layer`, `Metadata & Feedback Systems`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `extractive_summarize()` (e.g. with `_run_summarization()` and `preprocess()`) actually correct?**
  _`extractive_summarize()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `FeedbackRequest` (e.g. with `app/api/info.py GET /models  — list available summarisation modes and active mod` and `Returns available summarisation modes and the active transformer model.`) actually correct?**
  _`FeedbackRequest` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 6 inferred relationships involving `_run_summarization()` (e.g. with `extractive_summarize()` and `abstractive_summarize()`) actually correct?**
  _`_run_summarization()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Are the 8 inferred relationships involving `get_settings()` (e.g. with `create_app()` and `health_check()`) actually correct?**
  _`get_settings()` has 8 INFERRED edges - model-reasoned connections that need verification._