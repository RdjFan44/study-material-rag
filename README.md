# 📚 Study Material RAG

A fully local document Q&A system. Upload your own PDFs, DOCX, and PPTX files, ask questions in plain English, and get answers grounded in your actual study material — with source citations showing exactly which file and page the answer came from. No cloud APIs, runs entirely on your machine.

---

## ✨ Features

- 📄 **Multi-format support** — ingest PDF, DOCX, and PPTX files
- 🔍 **Semantic search** — finds relevant content by meaning, not just keywords
- 🧠 **Fully local and offline** — embeddings and LLM run entirely on your machine
- 📌 **Source citations** — every answer shows which file and page it came from
- ⚡ **Streaming responses** — answers appear word by word, no waiting
- 🔗 **Pairs with Voice AI Tutor** — share the same knowledge base for voice-based Q&A

---

## 🏗️ How It Works

```
Your File (PDF / DOCX / PPTX)
        │
        ▼
[Parser]          Extract raw text page by page / slide by slide
        │
        ▼
[Chunker]         Split into 500-char overlapping segments
        │
        ▼
[Embeddings]      Convert each chunk to a vector (all-MiniLM-L6-v2, local)
        │
        ▼
[ChromaDB]        Store vectors on disk — persists between sessions
        │
  (query time)
        │
Your Question → embed → similarity search → top 3 chunks retrieved
        │
        ▼
[Ollama LLaMA 3.1 8B]   Answer grounded in retrieved chunks
        │
        ▼
Answer + Source (file name + page number)
```

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| PDF Parsing | PyMuPDF |
| DOCX Parsing | python-docx |
| PPTX Parsing | python-pptx |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector Store | ChromaDB — local, persistent |
| LLM | Ollama — LLaMA 3.1 8B |

---

## 📋 Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) installed and running

**Pull the LLM model:**
```bash
ollama pull llama3.1:8b
```

---

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/RdjFan44/study-material-rag.git
cd study-material-rag

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🎮 Usage

### 1 — Ingest your files

```bash
python ingest.py notes.pdf
python ingest.py slides.pptx lecture.docx
```

Each file only needs to be ingested once — vectors persist in `chroma_db/` between sessions.

### 2 — Ask questions

```bash
python query.py
```

Type your question and get an answer with page/slide citations. Type `sources` to see all ingested files, `exit` to quit.

---

## 📁 Project Structure

```
study-material-rag/
├── ingest.py        # CLI to parse and store documents
├── query.py         # CLI to ask questions
├── rag.py           # Core RAG logic — chunking, embedding, retrieval
├── config.py        # Model settings, chunk size, DB path
├── requirements.txt
└── chroma_db/       # Auto-created on first ingest (gitignored)
```

---

## ⚙️ Configuration

All settings are in `config.py`:

```python
CHUNK_SIZE      = 500        # characters per chunk
CHUNK_OVERLAP   = 50         # overlap between chunks
TOP_K           = 3          # number of chunks retrieved per query
OLLAMA_MODEL    = "llama3.1:8b"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
```

---

## 🔗 Integration with Voice AI Tutor

This project pairs with [Voice AI Tutor](https://github.com/RdjFan44/voice-ai-tutor). Once you have ingested your study material here, the tutor can optionally reference the same knowledge base to ground its spoken answers in your actual notes.

Say *"from my notes, explain capital budgeting"* to the tutor and it retrieves from this project's ChromaDB automatically.

---

## 📄 License

MIT