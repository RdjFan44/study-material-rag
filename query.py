import json
import urllib.request
from rag import RAGSystem
from config import OLLAMA_MODEL, OLLAMA_URL, TOP_K


def ask_llm(question, context):
    system = (
        "You are a helpful study assistant. Answer using ONLY the provided "
        "context from the student's own study material. "
        "If the context doesn't contain enough information, say so clearly. "
        "Always reference which source and page the information came from."
    )
    user_msg = (
        f"Context from study material:\n\n{context}\n\n"
        f"Question: {question}"
    )
    payload = json.dumps({
        "model":    OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user",   "content": user_msg},
        ],
        "stream": True,
    }).encode()

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    print("\nAssistant: ", end="", flush=True)
    with urllib.request.urlopen(req) as response:
        for line in response:
            if not line.strip():
                continue
            chunk = json.loads(line.decode())
            token = chunk.get("message", {}).get("content", "")
            if token:
                print(token, end="", flush=True)
            if chunk.get("done"):
                break
    print()


def main():
    rag = RAGSystem()

    sources = rag.list_sources()
    if not sources:
        print("No documents ingested yet.")
        print("Run: python ingest.py your_notes.pdf")
        return

    print("=" * 50)
    print("  Study Material RAG")
    print(f"  Loaded: {', '.join(sources)}")
    print("  Type 'sources' to list files | 'exit' to quit")
    print("=" * 50)

    while True:
        try:
            question = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("exit", "quit", "bye"):
            print("Goodbye!")
            break
        if question.lower() == "sources":
            for s in rag.list_sources():
                print(f"  • {s}")
            continue

        docs, metas = rag.retrieve(question, top_k=TOP_K)
        if not docs:
            print("Nothing found in your notes for that question.")
            continue

        # Build context string with source labels
        context = "\n\n".join(
            f"[{m['source']} — Page {m['page']}]\n{doc}"
            for doc, m in zip(docs, metas)
        )

        ask_llm(question, context)

        print("\n📄 Sources used:")
        for m in metas:
            print(f"   • {m['source']} — Page {m['page']}")


if __name__ == "__main__":
    main()