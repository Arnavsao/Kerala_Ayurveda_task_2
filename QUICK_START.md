# Quick Start Guide

## Setup (2 minutes)

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add API key
echo "GEMINI_API_KEY=your-key-here" > .env

# 4. Run extraction
python extract.py
```

## What It Does

1. Loads `ayurveda_chapter_1_and_2.pdf`
2. Extracts text and creates embeddings
3. Queries for specific shlokas using semantic search
4. Extracts structured JSON with 6 fields per shloka
5. Saves results to `extraction_output.json`

## Expected Output

```
============================================================
Ayurveda Scripture Extraction Pipeline
============================================================
Loading PDF: ayurveda_chapter_1_and_2.pdf
Loaded 10 pages (12543 characters)
Created 28 chunks
Initializing embeddings and vector store...
Vector store ready

============================================================
Starting Extraction
============================================================

[1/5] Query: CHAPTER 1 SUTRASTHANA Shloka 1 Sanskrit tra...
Extracted: Chapter 1, Shloka 1

[2/5] Query: CHAPTER 1 SUTRASTHANA Shloka 2 Sanskrit tra...
Extracted: Chapter 1, Shloka 2
...
```

## Files Generated

- `extraction_output.json` - Structured extraction results
- `.env` - API key (gitignored)

## Common Issues

### ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### API Key Error
Get key from: https://aistudio.google.com/apikey
Add to `.env` file

### PDF Not Found
Ensure `ayurveda_chapter_1_and_2.pdf` is in the same directory

## Code Walkthrough

### 1. PDF Loading (Lines 28-50)
```python
loader = PyPDFLoader(file_path)
documents = loader.load()
```
- Uses LangChain's PyPDFLoader
- Extracts text from all pages
- Concatenates into single string

### 2. Chunking (Lines 41-47)
```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)
```
- Splits into 500-character chunks
- 100-character overlap prevents context loss
- Separators: paragraph → sentence → word

### 3. Embeddings (Lines 53-65)
```python
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vector_store = FAISS.from_texts(chunks, embeddings)
```
- Creates 384-dimensional vectors
- Stores in FAISS for fast similarity search
- Runs on CPU (no GPU needed)

### 4. Extraction (Lines 68-126)
```python
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=prompt
)
```
- Retrieves top 5 relevant chunks
- Sends to Gemini with extraction prompt
- Parses JSON response

## Interview Prep

### Q: Why did you use RAG instead of direct LLM extraction?
**A:** PDFs have complex structure (headers, footers, page breaks). RAG retrieves only relevant chunks, reducing noise and improving accuracy. Also handles documents larger than LLM context window.

### Q: Why FAISS over other vector databases?
**A:** FAISS is lightweight, runs in-memory, and fast for <100k documents. For this 2-chapter use case, it's perfect. For production, I'd consider Pinecone or Weaviate for persistence.

### Q: Why HuggingFace embeddings instead of OpenAI?
**A:** 1) No API costs, 2) Runs locally, 3) No data sent externally, 4) Consistent performance. Trade-off is slightly lower quality than OpenAI's ada-002.

### Q: How would you improve this for production?
**A:**
1. Add error retry logic with exponential backoff
2. Implement batch processing for multiple PDFs
3. Add validation layer to verify JSON schema
4. Cache embeddings for repeated runs
5. Add logging and monitoring
6. Implement post-processing to deduplicate shlokas
7. Add unit tests for each function

### Q: What if the PDF has images or tables?
**A:** Current implementation extracts only text. For images, I'd use OCR (Tesseract/EasyOCR). For tables, I'd use specialized parsers like Camelot or pdfplumber.

### Q: How do you prevent hallucinations?
**A:**
1. Strict prompt: "Extract only if present"
2. Use null for missing fields
3. Temperature=0 for deterministic output
4. Retrieval limits context to actual document
5. JSON schema validation
