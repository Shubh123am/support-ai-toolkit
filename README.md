# Internal Support AI System

Three-component AI system built for an internal support team:

1. **RAG Q&A Tool** — LangChain + FAISS + Ollama (fully local, free)
2. **Ticket Classifier** — Fine-tuned DistilBERT, 88% F1 on 11 support categories
3. **Ingestion Pipeline** — Weekly automated re-embedding with atomic index swap

---

## Project Structure

```
├── rag_qa_tool/
│   ├── data/docs/          # Markdown KB articles (add your own here)
│   ├── index/              # FAISS index (auto-generated, gitignore this)
│   ├── ingest.py           # Build/rebuild the vector index
│   ├── query.py            # Interactive Q&A CLI
│   └── requirements.txt
│
├── ticket_classifier/
│   ├── data/               # train/val/test CSVs + label maps (auto-generated)
│   ├── model/              # Fine-tuned model weights (download from Kaggle)
│   ├── prepare_data.py     # Download Bitext dataset, split, save CSVs
│   ├── train_distilbert_kaggle.py   # Fine-tuning script — run on Kaggle GPU
│   ├── infer.py            # Local CPU inference
│   └── requirements.txt
│
└── pipeline/
    ├── weekly_ingest.py    # Scheduled re-ingestion script
    ├── SCHEDULING.md       # Cron / Task Scheduler setup
    └── pipeline.log        # Auto-generated run log
```

---

## Setup

### 1. Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com) installed and running with:
  ```
  ollama pull nomic-embed-text
  ollama pull llama3
  ```

### 2. Create virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
```

### 3. Install RAG dependencies
```bash
pip install -r rag_qa_tool/requirements.txt
```

---

## RAG Q&A Tool

```bash
# 1. Index the knowledge base (run once, re-run after adding docs)
python rag_qa_tool/ingest.py

# 2. Ask questions
python rag_qa_tool/query.py
# or single question:
python rag_qa_tool/query.py --question "How do I process a refund?"
```

**Add your own docs**: drop `.md` files into `rag_qa_tool/data/docs/` and re-run `ingest.py`.

---

## Ticket Classifier

### Step 1 — Prepare data (local, no GPU needed)
```bash
pip install -r ticket_classifier/requirements.txt
python ticket_classifier/prepare_data.py
```
Downloads ~27k labeled tickets from HuggingFace Hub, saves train/val/test CSVs.

### Step 2 — Fine-tune DistilBERT (Kaggle — free GPU)
1. Go to [kaggle.com](https://kaggle.com) > New Notebook
2. Upload `ticket_classifier/train_distilbert_kaggle.py`
3. Upload `ticket_classifier/data/` as a Kaggle Dataset
4. Enable GPU: Settings > Accelerator > GPU T4 x1
5. Run — takes ~15-20 min. Download the output model folder.

### Step 3 — Local inference (CPU, no GPU needed)
```bash
# Place downloaded model folder at ticket_classifier/model/
python ticket_classifier/infer.py --text "I cannot access my account"
# or interactive:
python ticket_classifier/infer.py
```

---

## Weekly Pipeline

```bash
# Manual run
python pipeline/weekly_ingest.py

# Force rebuild even if no docs changed
python pipeline/weekly_ingest.py --force
```

See `pipeline/SCHEDULING.md` for cron and Windows Task Scheduler setup.

---

## Tech Stack

| Component | Tech |
|---|---|
| Embeddings | nomic-embed-text (Ollama, local, free) |
| Vector store | FAISS (in-process, no server) |
| LLM for generation | llama3 (Ollama, local, free) |
| Orchestration | LangChain |
| Classifier | DistilBERT (HuggingFace Transformers) |
| Training data | Bitext customer-support dataset (HuggingFace Hub) |
| Scheduling | Cron / Windows Task Scheduler |
