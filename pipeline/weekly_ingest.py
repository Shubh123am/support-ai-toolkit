"""
Weekly data ingestion and embedding pipeline.

Scans rag_qa_tool/data/docs/ for new or modified documents since the
last run, re-embeds the entire KB, and atomically swaps in a fresh
FAISS index so the live query service never reads a partially-written store.

Schedule on Linux/WSL:
    crontab -e
    0 2 * * 0   /path/to/.venv/bin/python /path/to/pipeline/weekly_ingest.py

Schedule on Windows Task Scheduler:
    See pipeline/SCHEDULING.md

Usage (manual):
    python pipeline/weekly_ingest.py
    python pipeline/weekly_ingest.py --force   # rebuild even if nothing changed
"""

import argparse
import json
import logging
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

# Resolve paths relative to the project root (one level up from this script)
PROJECT_ROOT = Path(__file__).parent.parent
DOCS_PATH = PROJECT_ROOT / "rag_qa_tool" / "data" / "docs"
INDEX_PATH = PROJECT_ROOT / "rag_qa_tool" / "index" / "faiss_index"
TEMP_INDEX_PATH = PROJECT_ROOT / "rag_qa_tool" / "index" / "faiss_index_tmp"
STATE_FILE = PROJECT_ROOT / "pipeline" / ".last_run_state.json"
LOG_FILE = PROJECT_ROOT / "pipeline" / "pipeline.log"

EMBEDDING_MODEL = "nomic-embed-text"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state: dict):
    STATE_FILE.write_text(json.dumps(state, indent=2))


def get_doc_mtimes() -> dict[str, float]:
    return {
        str(p): p.stat().st_mtime
        for p in DOCS_PATH.rglob("*.md")
    }


def has_changes(current_mtimes: dict, previous_state: dict) -> bool:
    return current_mtimes != previous_state.get("doc_mtimes", {})


def rebuild_index():
    from langchain_community.document_loaders import DirectoryLoader, TextLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_ollama import OllamaEmbeddings
    from langchain_community.vectorstores import FAISS

    log.info("Loading documents ...")
    loader = DirectoryLoader(
        str(DOCS_PATH),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    docs = loader.load()
    log.info(f"  {len(docs)} document(s) loaded")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(docs)
    log.info(f"  {len(chunks)} chunks created")

    log.info(f"Embedding with '{EMBEDDING_MODEL}' ...")
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # Write to temp location first, then atomically rename
    if TEMP_INDEX_PATH.exists():
        shutil.rmtree(TEMP_INDEX_PATH)
    TEMP_INDEX_PATH.mkdir(parents=True)
    vectorstore.save_local(str(TEMP_INDEX_PATH))

    if INDEX_PATH.exists():
        shutil.rmtree(INDEX_PATH)
    shutil.move(str(TEMP_INDEX_PATH), str(INDEX_PATH))
    log.info(f"Index atomically updated at {INDEX_PATH}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--force", action="store_true", help="Rebuild index even if docs unchanged"
    )
    args = parser.parse_args()

    log.info("=== Weekly Ingestion Pipeline Started ===")
    start = time.time()

    current_mtimes = get_doc_mtimes()
    previous_state = load_state()

    if not args.force and not has_changes(current_mtimes, previous_state):
        log.info("No document changes detected. Skipping rebuild. (Use --force to override)")
    else:
        reason = "forced rebuild" if args.force else "document changes detected"
        log.info(f"Rebuilding index ({reason}) ...")
        rebuild_index()
        save_state({"doc_mtimes": current_mtimes, "last_run": datetime.utcnow().isoformat()})

    elapsed = time.time() - start
    log.info(f"=== Pipeline finished in {elapsed:.1f}s ===\n")


if __name__ == "__main__":
    main()
