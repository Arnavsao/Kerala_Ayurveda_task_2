# Ayurveda Scripture Extraction Pipeline

A LangChain-based RAG pipeline that extracts structured data from Ayurveda scripture PDFs using HuggingFace embeddings and Gemini 2.5 Flash.

## Overview

This project extracts structured information from `ayurveda_chapter_1_and_2.pdf` containing 2 chapters of Ayurveda scriptures. The pipeline uses semantic search to retrieve relevant content and LLM-based extraction to produce clean JSON output.

### Extracted Fields

```json
{
  "chapter_number": 1,
  "chapter_name": "SUTRASTHANA",
  "section": "The Three Doshas",
  "shloka_number": 3,
  "shloka_text": "वायुः पित्तं कफश्चेति त्रयो दोषाः समासतः",
  "shloka_translation": "Vayu (air), Pitta (fire), and Kapha (water) are the three doshas."
}
```

## Architecture

```
PDF Input (ayurveda_chapter_1_and_2.pdf)
            │
            ▼
    PyPDFLoader (Extract Text)
            │
            ▼
    RecursiveCharacterTextSplitter
    (500 chars, 100 overlap)
            │
            ▼
    HuggingFace Embeddings
    (all-MiniLM-L6-v2)
            │
            ▼
    FAISS Vector Store
            │
            ▼
    Semantic Search (Top-5)
            │
            ▼
    Gemini 2.5 Flash
    (JSON Extraction)
            │
            ▼
    extraction_output.json
```

## Setup

### 1. Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file:

```bash
GEMINI_API_KEY=your-api-key-here
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey)

### 3. Run Extraction

```bash
python extract.py
```

## Implementation Details

### PDF Loading

```python
loader = PyPDFLoader(file_path)
documents = loader.load()
full_text = "\n\n".join([doc.page_content for doc in documents])
```

### Text Chunking

```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
    separators=["\n\n", "\n", ".", " "]
)
```

### Embeddings & Vector Store

```python
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={'device': 'cpu'}
)
vector_store = FAISS.from_texts(chunks, embeddings)
```

### LLM Extraction

```python
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=prompt
)
```

## Example Output

```json
{
  "total_extractions": 5,
  "extractions": [
    {
      "chapter_number": 1,
      "chapter_name": "SUTRASTHANA",
      "section": "Introduction to Ayurveda",
      "shloka_number": 1,
      "shloka_text": "आयुर्वेदः सर्वभूतहितार्थम्...",
      "shloka_translation": "Ayurveda has emerged for the welfare..."
    }
  ]
}
```

## Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `CHUNK_SIZE` | 500 | Characters per chunk |
| `CHUNK_OVERLAP` | 100 | Overlap between chunks |
| `TOP_K` | 5 | Retrieved chunks per query |
| `EMBEDDING_MODEL` | all-MiniLM-L6-v2 | Sentence transformer model |
| `LLM_MODEL` | gemini-2.5-flash | Google's latest model |

## Key Features

- **PDF Native**: Directly processes PDF files without manual text extraction
- **RAG Pipeline**: Combines retrieval and generation for accurate extraction
- **Local Embeddings**: Runs HuggingFace models on CPU (no GPU required)
- **Semantic Search**: FAISS enables fast similarity-based retrieval
- **Unicode Support**: Handles Sanskrit Devanagari script correctly
- **Structured Output**: Enforces JSON schema with null for missing fields

## Tech Stack

```
Python 3.10+
├── LangChain 1.2.0+         (Orchestration)
├── PyPDF 6.5.0+             (PDF parsing)
├── HuggingFace Transformers (Embeddings)
├── FAISS 1.13.1+            (Vector search)
└── Google GenAI 1.56.0+     (LLM)
```

## Evaluation Approach

### Accuracy Testing
- Manually verify 20-30 random extractions against source PDF
- Target: >95% precision on field extraction
- Check for hallucinations or fabricated content

### Completeness Check
- Ensure all present fields are extracted
- Verify null is used correctly for missing data
- No silent failures or partial extractions

### JSON Validation
- 100% valid JSON output
- Schema compliance for all outputs
- Proper Unicode encoding for Sanskrit

## Project Structure

```
.
├── extract.py                    # Main pipeline
├── requirements.txt              # Dependencies
├── ayurveda_chapter_1_and_2.pdf # Input document
├── extraction_output.json        # Results
├── RESULTS.md                    # Analysis & samples
├── .env                          # API key (gitignored)
└── .gitignore                    # Exclusions
```

## Notes

- First run downloads ~80MB embedding model
- FAISS runs in-memory (suitable for documents up to 100 pages)
- Temperature set to 0 for deterministic extraction
- Prompt engineering prevents hallucination of missing fields

## Interview Talking Points

1. **Why RAG?** - PDF structure makes direct extraction difficult; RAG retrieves relevant context first
2. **Why HuggingFace embeddings?** - Open-source, runs locally, no API costs
3. **Why FAISS?** - Fast approximate nearest neighbor search, scales well
4. **Why Gemini 2.5 Flash?** - Strong reasoning, fast, free tier available
5. **Chunk overlap?** - Prevents loss of context at chunk boundaries
6. **Error handling?** - Graceful fallback to null fields on parse errors
# Kerala_Ayurveda_task_2
