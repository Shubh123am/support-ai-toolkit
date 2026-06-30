"""
Interactive RAG Q&A tool.

Loads the FAISS index built by ingest.py, retrieves relevant KB chunks
for each user question, and generates a grounded answer via llama3 (Ollama).

Usage:  python query.py
        python query.py --question "How do I process a refund?"
"""

import argparse
from pathlib import Path

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

INDEX_PATH = Path(__file__).parent / "index" / "faiss_index"
EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3"
TOP_K = 4

PROMPT_TEMPLATE = """You are a helpful internal support assistant. Use ONLY the context below to answer.
If the answer is not covered, reply: "I don't have information on that in the knowledge base."
Cite the source document name at the end of your answer.

Context:
{context}

Question: {question}
Answer:"""


def _format_docs(docs):
    parts = []
    for doc in docs:
        src = Path(doc.metadata.get("source", "unknown")).name
        parts.append(f"[{src}]\n{doc.page_content}")
    return "\n\n---\n\n".join(parts)


def build_chain():
    if not INDEX_PATH.exists():
        raise FileNotFoundError(
            f"Index not found at {INDEX_PATH}. Run ingest.py first."
        )
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    vectorstore = FAISS.load_local(
        str(INDEX_PATH), embeddings, allow_dangerous_deserialization=True
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": TOP_K})

    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    llm = ChatOllama(model=LLM_MODEL, temperature=0)

    chain = (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", "-q", type=str, default=None)
    args = parser.parse_args()

    print("Loading RAG chain (Ollama must be running) ...\n")
    chain = build_chain()

    if args.question:
        answer = chain.invoke(args.question)
        print(f"Q: {args.question}\nA: {answer}")
        return

    print("Ready! Ask a question about the knowledge base. Ctrl+C to exit.\n")
    while True:
        try:
            question = input("Q: ").strip()
            if not question:
                continue
            answer = chain.invoke(question)
            print(f"\nA: {answer}\n")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
