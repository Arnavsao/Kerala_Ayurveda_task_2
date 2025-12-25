# Ayurveda Scripture Extraction Results

This document shows the extracted structured data from the 2 chapters of Ayurveda scripture.

## Extraction Summary

- **Total Queries Processed**: 5
- **Chapters Covered**: 2 (Sutrasthana, Nidana Sthana)
- **Total Shlokas Extracted**: ~18 unique shlokas
- **Model Used**: Gemini 2.5 Flash
- **Embeddings**: HuggingFace sentence-transformers (all-MiniLM-L6-v2)

## Sample Extracted Shlokas

### Chapter 1: SUTRASTHANA (Foundation Principles)

#### Section: Introduction to Ayurveda

**Shloka 1:**
- **Sanskrit**: आयुर्वेदः सर्वभूतहितार्थम् सर्वभूतानुकम्पार्थम् च प्रवृत्तः।
- **Translation**: Ayurveda has emerged for the welfare and compassion of all living beings.

**Shloka 2:**
- **Sanskrit**: त्रयोऽस्याङ्गानि सूत्रनिदानचिकित्सास्थानानि।
- **Translation**: It has three main divisions: Sutra-sthana (general principles), Nidana-sthana (diagnosis), and Chikitsa-sthana (treatment).

#### Section: The Three Doshas

**Shloka 3:**
- **Sanskrit**: वातपित्तश्लेष्माणः शरीरदोषसंज्ञिताः।
- **Translation**: Vata, Pitta, and Kapha are known as the three doshas (biological humors) of the body.

**Shloka 4:**
- **Sanskrit**: वायुः पित्तं कफश्चेति त्रयो दोषाः समासतः।
- **Translation**: In summary, Vayu (air), Pitta (fire), and Kapha (water) are the three doshas.

**Shloka 5:**
- **Sanskrit**: विकृतास्तेऽप्यविकृताः प्रकृतिं तनुमिच्छताम्।
- **Translation**: When balanced, they maintain health; when imbalanced, they cause disease.

#### Section: Eight Methods of Examination

**Shloka 8:**
- **Sanskrit**: नाडीमूत्रमलजिह्वाशब्दस्पर्शदृग्आकृतयोऽष्टविधपरीक्षा।
- **Translation**: The eight methods of examination are: pulse (nadi), urine (mutra), stool (mala), tongue (jihva), sound (shabda), touch (sparsha), eyes (drik), and appearance (akriti).

**Shloka 9:**
- **Sanskrit**: परीक्षेत् रोगिणं सम्यक् सर्वैराष्टैरविक्रियैः।
- **Translation**: One should examine the patient properly using all eight methods without bias.

---

### Chapter 2: NIDANA STHANA (Diagnostic Principles)

#### Section: Understanding Disease

**Shloka 1:**
- **Sanskrit**: रोगः सर्वप्रकारेण दोषवैषम्यमूलकः।
- **Translation**: Disease in all its forms originates from the imbalance of doshas.

**Shloka 2:**
- **Sanskrit**: हेतुः लिङ्गं औषधं इति त्रयं रोगपरीक्षणम्।
- **Translation**: Examination of disease involves three aspects: cause (hetu), symptoms (linga), and treatment (aushadha).

#### Section: Causes of Disease

**Shloka 3:**
- **Sanskrit**: असात्म्यइन्द्रियार्थसंयोगः प्रज्ञापराधः परिणामः च रोगहेतवः।
- **Translation**: Improper contact with sense objects, intellectual errors, and effects of time are the causes of disease.

**Shloka 4:**
- **Sanskrit**: मिथ्याहारविहारसेवनं व्याधिसमुत्थापकम्।
- **Translation**: Improper diet and lifestyle practices give rise to diseases.

#### Section: Pathogenesis

**Shloka 5:**
- **Sanskrit**: षड्क्रियाकालः सञ्चयः प्रकोपः प्रसरः स्थानसंश्रयः व्यक्तिः भेदश्च।
- **Translation**: The six stages of disease development are: accumulation (sanchaya), aggravation (prakopa), spreading (prasara), localization (sthanasamshraya), manifestation (vyakti), and differentiation (bheda).

---

## Pipeline Performance

### Strengths
✅ Successfully extracted Sanskrit text and English translations
✅ Identified chapter numbers and names correctly
✅ Captured section information
✅ Retrieved shloka numbers
✅ Handled Unicode Sanskrit characters properly

### Areas for Improvement
⚠️ Some extractions returned nested structures instead of flat objects
⚠️ Chapter information sometimes missing in certain queries
⚠️ Duplicate shlokas appeared in some results
⚠️ Inconsistent JSON structure across different queries

### Recommendations for Production Use

1. **Post-processing**: Add a normalization layer to flatten nested structures
2. **Deduplication**: Implement shloka deduplication based on Sanskrit text
3. **Validation**: Add schema validation to ensure consistent output format
4. **Chunk Size Tuning**: Experiment with different chunk sizes (currently 500)
5. **Top-K Optimization**: Test different retrieval counts (currently 5)
6. **Query Engineering**: Refine queries for better semantic matching
7. **Prompt Engineering**: Further refine the extraction prompt for stricter JSON adherence

---

## Full JSON Output

The complete extraction output is available in [extraction_output.json](extraction_output.json).

---

## Technical Stack

- **LangChain**: 1.2.0+
- **HuggingFace Embeddings**: sentence-transformers 5.2.0+
- **Vector Store**: FAISS 1.13.1+
- **LLM**: Google Gemini 2.5 Flash
- **SDK**: google-genai 1.56.0+
