import os
import fitz
import chromadb
from docx import Document
from pptx import Presentation
from sentence_transformers import SentenceTransformer
from config import DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, TOP_K


class RAGSystem:
    def __init__(self):
        print("Loading embedding model...")
        self.model      = SentenceTransformer(EMBEDDING_MODEL)
        self.client     = chromadb.PersistentClient(path=DB_PATH)
        self.collection = self.client.get_or_create_collection(COLLECTION_NAME)
        print("Ready.")

    # ── Ingestion ────────────────────────────────────────────────
    def ingest(self, file_path):
        filename = os.path.basename(file_path)
        ext      = os.path.splitext(file_path)[1].lower()

        if self._already_ingested(filename):
            print(f"Already ingested: {filename} — skipping. "
                  f"Delete chroma_db/ to re-ingest.")
            return

        if ext == ".pdf":
            chunks, metas = self._parse_pdf(file_path)
        elif ext == ".docx":
            chunks, metas = self._parse_docx(file_path)
        elif ext == ".pptx":
            chunks, metas = self._parse_pptx(file_path)
        else:
            print(f"Unsupported format: {ext}  (supported: .pdf .docx .pptx)")
            return

        if not chunks:
            print(f"No text found in {filename}")
            return

        print(f"Embedding {len(chunks)} chunks from {filename}...")
        embeddings = self.model.encode(chunks, show_progress_bar=True).tolist()

        base = self.collection.count()
        ids  = [f"{filename}_chunk_{base + i}" for i in range(len(chunks))]

        self.collection.add(
            documents=chunks,
            embeddings=embeddings,
            metadatas=metas,
            ids=ids,
        )
        print(f"✓ Done — {len(chunks)} chunks stored")

    def _parse_pdf(self, file_path):
        filename = os.path.basename(file_path)
        doc      = fitz.open(file_path)
        chunks, metas = [], []
        for page_num, page in enumerate(doc):
            text = page.get_text().strip()
            if not text:
                continue
            for i in range(0, len(text), CHUNK_SIZE - CHUNK_OVERLAP):
                chunk = text[i : i + CHUNK_SIZE].strip()
                if len(chunk) > 80:
                    chunks.append(chunk)
                    metas.append({"source": filename, "page": f"p.{page_num + 1}"})
        doc.close()
        return chunks, metas

    def _parse_docx(self, file_path):
        filename  = os.path.basename(file_path)
        doc       = Document(file_path)
        full_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        chunks, metas = [], []
        idx = 1
        for i in range(0, len(full_text), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk = full_text[i : i + CHUNK_SIZE].strip()
            if len(chunk) > 80:
                chunks.append(chunk)
                metas.append({"source": filename, "page": f"chunk {idx}"})
                idx += 1
        return chunks, metas

    def _parse_pptx(self, file_path):
        filename = os.path.basename(file_path)
        prs      = Presentation(file_path)
        chunks, metas = [], []
        for slide_num, slide in enumerate(prs.slides, 1):
            text = "\n".join(
                shape.text
                for shape in slide.shapes
                if hasattr(shape, "text") and shape.text.strip()
            )
            if not text.strip():
                continue
            for i in range(0, len(text), CHUNK_SIZE - CHUNK_OVERLAP):
                chunk = text[i : i + CHUNK_SIZE].strip()
                if len(chunk) > 80:
                    chunks.append(chunk)
                    metas.append({"source": filename, "page": f"slide {slide_num}"})
        return chunks, metas

    def _already_ingested(self, filename):
        results = self.collection.get(where={"source": filename})
        return len(results["ids"]) > 0

    # ── Retrieval ────────────────────────────────────────────────
    def retrieve(self, query, top_k=TOP_K):
        count = self.collection.count()
        if count == 0:
            return [], []
        embedding = self.model.encode([query]).tolist()
        results   = self.collection.query(
            query_embeddings=embedding,
            n_results=min(top_k, count),
        )
        return results["documents"][0], results["metadatas"][0]

    def list_sources(self):
        results = self.collection.get(include=["metadatas"])
        if not results["ids"]:
            return []
        return sorted(set(m["source"] for m in results["metadatas"]))