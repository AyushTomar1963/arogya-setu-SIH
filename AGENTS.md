# AGENTS.md

## Cursor Cloud specific instructions

Arogya Sahayak is a single Python service: a FastAPI app (`app.py`) that serves a
Twilio WhatsApp webhook backed by a RAG pipeline (`ragpipeline.py`, dense Vertex AI
embeddings + sparse TF-IDF) plus an optional translation helper (`translator.py`).
There is no frontend and no test suite in the repo.

### Environment
- Python deps install into a local virtualenv at `venv/` (created by the startup update script). Run tools via `venv/bin/python`, `venv/bin/pytest`, etc., or activate with `source venv/bin/activate`.
- `requirements.txt` is incomplete. The app also needs `langchain-openai` (imported by `ragpipeline.py`) and `python-multipart` (required by FastAPI for the `Form(...)` webhook). These are installed by the update script, not by `requirements.txt`.

### Lint / test / build / run
- Lint: `venv/bin/black --check .` and `venv/bin/flake8 --max-line-length=100 app.py ragpipeline.py translator.py data_ingest.py`. Always scope flake8 to the source files — running it on `.` also scans `venv/` and floods output. Source files are not currently black-formatted and flake8 reports a couple of minor pre-existing warnings (`F824`, `F541`); these are existing code state, not env problems.
- Test: none exist. `venv/bin/pytest` collects 0 items.
- Build: none (pure Python). The committed `dockerfile` is empty.
- Run: `venv/bin/uvicorn app:app --host 0.0.0.0 --port 8000 --reload`.

### Important caveats when running the app
- `app.py` line 8 imports `from ragpipline import get_rag_response`, but the module file is `ragpipeline.py` (missing `e`). As committed the app fails to import with `ModuleNotFoundError: No module named 'ragpipline'`. This is a pre-existing code bug, not an environment issue.
- Importing `ragpipeline.py` runs heavy side effects at module load and will fail without external resources: it raises if `OPENAI_API_KEY` is unset, then loads `tfidf_vectorizer.pkl` and `rag_sources/id_to_text.json` (neither is committed; they are produced by `python data_ingest.py`, which itself needs GCP), and initializes Vertex AI against a hardcoded GCP project. Full RAG responses therefore require OpenAI + Google Cloud Vertex AI credentials and a deployed Matching Engine index.
- The genuinely runnable-without-secrets surface is the FastAPI server itself: `GET /` (health check) and the first-time-user welcome path of `POST /webhook` (returns TwiML XML). Only the returning-user branch of `/webhook` calls the RAG pipeline.
- To exercise the server without OpenAI/GCP, inject a stub module named `ragpipline` into `sys.modules` (providing `get_rag_response(query)`) before `import app`, then run uvicorn. This runs the real `app.py` webhook/TwiML logic while bypassing the paid RAG dependency.
