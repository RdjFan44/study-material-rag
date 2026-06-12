import sys
import os
from rag import RAGSystem

SUPPORTED = (".pdf", ".docx", ".pptx")


def main():
    if len(sys.argv) < 2:
        print("Usage: python ingest.py file.pdf [file.docx] [file.pptx] ...")
        sys.exit(1)

    rag = RAGSystem()

    for path in sys.argv[1:]:
        if not os.path.exists(path):
            print(f"Not found: {path}")
            continue
        if not path.lower().endswith(SUPPORTED):
            print(f"Skipping unsupported file: {path}")
            continue
        rag.ingest(path)

    sources = rag.list_sources()
    print(f"\nAll stored sources ({len(sources)}):")
    for s in sources:
        print(f"  • {s}")


if __name__ == "__main__":
    main()