"""
Ayurveda Scripture Extraction Pipeline
Extracts structured data from Ayurveda PDF using RAG (Retrieval-Augmented Generation)
"""

import json
import os
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from google import genai

load_dotenv()

# Configuration
INPUT_FILE = "ayurveda_chapter_1_and_2.pdf"
OUTPUT_FILE = "extraction_output.json"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
TOP_K = 5

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def load_and_chunk_pdf(file_path):
    """Load PDF and split into chunks for processing."""
    print(f"Loading PDF: {file_path}")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF not found: {file_path}")

    loader = PyPDFLoader(file_path)
    documents = loader.load()
    full_text = "\n\n".join([doc.page_content for doc in documents])

    print(f"Loaded {len(documents)} pages ({len(full_text)} characters)")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " "]
    )

    chunks = text_splitter.split_text(full_text)
    print(f"Created {len(chunks)} chunks")

    return chunks


def create_vector_store(chunks):
    """Create FAISS vector store with HuggingFace embeddings."""
    print("Initializing embeddings and vector store...")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'}
    )

    vector_store = FAISS.from_texts(chunks, embeddings)
    print("Vector store ready")

    return vector_store


def extract_with_gemini(context, query):
    """Extract structured data from context using Gemini."""
    prompt = f"""Extract Ayurveda scripture data from the text below.

Required fields (extract only if present):
- chapter_number: Integer (look for "CHAPTER 1", "CHAPTER 2")
- chapter_name: String (e.g., "SUTRASTHANA", "NIDANA STHANA")
- section: String (section heading)
- shloka_number: Integer (verse number)
- shloka_text: String (Sanskrit text)
- shloka_translation: String (English translation)

Rules:
1. Return a single JSON object (not an array)
2. Use null for missing fields
3. Extract only information explicitly present in the text
4. No markdown formatting in output

Text:
{context}

Query: {query}

Return JSON only:"""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        result = response.text.strip()

        # Remove markdown code blocks if present
        if result.startswith("```"):
            lines = result.split('\n')
            result = '\n'.join(lines[1:-1]) if len(lines) > 2 else result
            result = result.replace("```json", "").replace("```", "").strip()

        extracted_data = json.loads(result)

        # Handle array response
        if isinstance(extracted_data, list) and len(extracted_data) > 0:
            extracted_data = extracted_data[0]

        return extracted_data

    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        return {
            "chapter_number": None,
            "chapter_name": None,
            "section": None,
            "shloka_number": None,
            "shloka_text": None,
            "shloka_translation": None
        }
    except Exception as e:
        print(f"Extraction error: {e}")
        raise


def extract_multiple_shlokas(vector_store, queries):
    """Process multiple extraction queries."""
    results = []

    for i, query in enumerate(queries, 1):
        print(f"\n[{i}/{len(queries)}] Query: {query[:50]}...")

        docs = vector_store.similarity_search(query, k=TOP_K)
        context = "\n\n".join([doc.page_content for doc in docs])

        result = extract_with_gemini(context, query)
        results.append(result)

        ch = result.get('chapter_number', 'N/A')
        sh = result.get('shloka_number', 'N/A')
        print(f"Extracted: Chapter {ch}, Shloka {sh}")

    return results


def main():
    """Main extraction pipeline."""
    print("=" * 60)
    print("Ayurveda Scripture Extraction Pipeline")
    print("=" * 60)

    if not os.getenv("GEMINI_API_KEY"):
        print("\nError: GEMINI_API_KEY not set")
        print("Add your API key to .env file")
        return

    chunks = load_and_chunk_pdf(INPUT_FILE)
    vector_store = create_vector_store(chunks)

    queries = [
        "CHAPTER 1 SUTRASTHANA Shloka 1 Sanskrit translation",
        "CHAPTER 1 SUTRASTHANA Shloka 2 Sanskrit translation",
        "CHAPTER 1 SUTRASTHANA Shloka 3 vata pitta kapha doshas",
        "CHAPTER 2 NIDANA STHANA Shloka 1 disease doshas imbalance",
        "CHAPTER 2 NIDANA STHANA Shloka 2 examination hetu linga aushadha"
    ]

    print("\n" + "=" * 60)
    print("Starting Extraction")
    print("=" * 60)

    results = extract_multiple_shlokas(vector_store, queries)

    print("\n" + "=" * 60)
    print("Extraction Complete")
    print("=" * 60)

    for i, result in enumerate(results, 1):
        print(f"\nResult {i}:")
        print(json.dumps(result, indent=2, ensure_ascii=False)[:200] + "...")

    output_data = {
        "total_extractions": len(results),
        "extractions": results
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
