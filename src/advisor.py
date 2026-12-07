import os
import re
import json
import time
import numpy as np
import requests
from openai import OpenAI
from src.consts import MODEL_DIR
from src.disease_kb import get_disease_entry

LANGUAGE_CODES = {
    "english": "en", "hindi": "hi", "bengali": "bn", "telugu": "te",
    "marathi": "mr", "tamil": "ta", "gujarati": "gu", "urdu": "ur",
    "kannada": "kn", "odia": "or", "oriya": "or", "malayalam": "ml",
    "punjabi": "pa", "assamese": "as", "maithili": "mai", "santali": "sat",
    "kashmiri": "ks", "nepali": "ne", "konkani": "gom", "manipuri": "mni-Mtei",
    "dogri": "doi", "bodo": "brx", "sanskrit": "sa", "sindhi": "sd",
    "bhojpuri": "bho", "spanish": "es", "french": "fr", "german": "de",
    "portuguese": "pt", "arabic": "ar", "chinese": "zh-CN", "mandarin": "zh-CN",
    "japanese": "ja", "korean": "ko", "indonesian": "id", "swahili": "sw",
    "russian": "ru", "turkish": "tr", "vietnamese": "vi", "thai": "th",
    "italian": "it", "dutch": "nl", "polish": "pl", "ukrainian": "uk",
    "persian": "fa", "farsi": "fa", "malay": "ms", "filipino": "tl",
    "tagalog": "tl", "hausa": "ha", "yoruba": "yo", "amharic": "am",
    "bengali (bangla)": "bn", "español": "es", "français": "fr",
}

class SmartAdvisor:
    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, timeout=8.0, max_retries=0)
        else:
            self.client = None
            print("WARNING: OPENAI_API_KEY not found in environment. Running in Offline Mock mode.")

        self.doc_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "documents")
        os.makedirs(self.doc_dir, exist_ok=True)

        self.index_path_embeddings = os.path.join(MODEL_DIR, "rag_embeddings.npy")
        self.index_path_chunks     = os.path.join(MODEL_DIR, "rag_chunks.json")
        self.cache_path            = os.path.join(MODEL_DIR, "advice_cache.json")

        # ── Pre-computed advice cache (PRIMARY — <2ms lookup) ─────────────
        self._advice_cache = {}
        if os.path.exists(self.cache_path):
            try:
                with open(self.cache_path, "r", encoding="utf-8") as f:
                    self._advice_cache = json.load(f)
                print(f"Loaded advice cache: {len(self._advice_cache)} diseases (instant lookup enabled)")
            except Exception as e:
                print(f"Warning: Could not load advice cache ({e}). Falling back to LLM.")

        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.chunks = []
        self.embeddings = None
        self._translation_cache = {}
        self.load_index()

    def load_index(self):
        """Load RAG index and build hybrid retrieval matrices."""
        if os.path.exists(self.index_path_chunks):
            try:
                with open(self.index_path_chunks, "r", encoding="utf-8") as f:
                    self.chunks = json.load(f)
                print(f"Loaded RAG index with {len(self.chunks)} chunks.")
            except Exception as e:
                print(f"Error loading RAG chunks: {e}")

        if os.path.exists(self.index_path_embeddings):
            try:
                self.embeddings = np.load(self.index_path_embeddings)
            except Exception as e:
                print(f"Notice: Dense embeddings not loaded ({e}).")

        # Build local high-dimensional TF-IDF vector space if chunks exist
        if self.chunks:
            self._build_tfidf_vector_space()

    def _build_tfidf_vector_space(self):
        """Build local sublinear n-gram vector space across all agricultural chunks."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            texts = [c["text"] for c in self.chunks]
            self.tfidf_vectorizer = TfidfVectorizer(
                ngram_range=(1, 3),
                sublinear_tf=True,
                stop_words="english",
                token_pattern=r"(?u)\b[\w\-\.]{2,}\b"
            )
            self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            print(f"[Advanced RAG] Built local semantic vector matrix: {self.tfidf_matrix.shape}")
        except Exception as e:
            print(f"[Advanced RAG] TF-IDF vectorizer setup notice: {e}")

    def index_documents(self):
        """Advanced semantic document chunker with agricultural metadata tagging."""
        all_chunks = []
        
        # Supported crop keywords for metadata extraction
        crops_known = ["apple", "potato", "tomato", "corn", "maize", "grape", "pepper", "strawberry", "citrus", "orange", "peach", "cherry", "squash", "soybean"]

        for filename in os.listdir(self.doc_dir):
            file_path = os.path.join(self.doc_dir, filename)
            content = ""

            if os.path.isfile(file_path) and (filename.endswith(".txt") or filename.endswith(".md")):
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                except Exception as e:
                    print(f"Error reading {filename}: {e}")
            elif os.path.isfile(file_path) and filename.endswith(".pdf"):
                try:
                    from pypdf import PdfReader
                    reader = PdfReader(file_path)
                    pages_text = [p.extract_text() or "" for p in reader.pages]
                    content = "\n\n".join(pages_text)
                except Exception as e:
                    print(f"Error reading PDF {filename}: {e}")

            if not content:
                continue

            # Semantic section splitting by double newline or headers
            raw_sections = [s.strip() for s in content.split("\n\n") if s.strip()]
            for sec_idx, sec in enumerate(raw_sections):
                # Detect crop metadata
                lower_sec = sec.lower()
                detected_crops = [c for c in crops_known if c in lower_sec or c in filename.lower()]
                primary_crop = detected_crops[0] if detected_crops else "general"

                # Tag section type (treatment, symptoms, preventative, dosage)
                category = "general"
                if any(w in lower_sec for w in ["spray", "fungicide", "chemical", "dose", "per liter", "mancozeb", "copper"]):
                    category = "chemical"
                elif any(w in lower_sec for w in ["organic", "neem", "biological", "trichoderma", "bio-control"]):
                    category = "biological"
                elif any(w in lower_sec for w in ["prevent", "cultural", "rotation", "pruning", "irrigation"]):
                    category = "preventative"
                elif any(w in lower_sec for w in ["symptom", "lesion", "blight", "spot", "halo"]):
                    category = "symptoms"

                # Chunk size normalization
                if len(sec) > 900:
                    sentences = sec.split(". ")
                    curr_chunk = ""
                    for s in sentences:
                        if len(curr_chunk) + len(s) < 700:
                            curr_chunk += s + ". "
                        else:
                            all_chunks.append({
                                "source": filename,
                                "chunk_id": f"{filename}_{sec_idx}_{len(all_chunks)}",
                                "crop": primary_crop,
                                "category": category,
                                "text": curr_chunk.strip()
                            })
                            curr_chunk = s + ". "
                    if curr_chunk:
                        all_chunks.append({
                            "source": filename,
                            "chunk_id": f"{filename}_{sec_idx}_{len(all_chunks)}",
                            "crop": primary_crop,
                            "category": category,
                            "text": curr_chunk.strip()
                        })
                else:
                    all_chunks.append({
                        "source": filename,
                        "chunk_id": f"{filename}_{sec_idx}",
                        "crop": primary_crop,
                        "category": category,
                        "text": sec
                    })

        if not all_chunks:
            print("No document chunks found to index.")
            return False

        self.chunks = all_chunks

        # Cache chunks
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(self.index_path_chunks, "w", encoding="utf-8") as f:
            json.dump(self.chunks, f, indent=4)

        # Build TF-IDF semantic space
        self._build_tfidf_vector_space()

        # Generate dense embeddings if OpenAI is available and has active quota
        if self.client:
            try:
                print(f"Generating dense OpenAI embeddings for {len(all_chunks)} chunks...")
                texts = [chunk["text"] for chunk in all_chunks]
                resp = self.client.embeddings.create(
                    model="text-embedding-3-small",
                    input=texts
                )
                embeddings_list = [d.embedding for d in resp.data]
                self.embeddings = np.array(embeddings_list, dtype=np.float32)
                np.save(self.index_path_embeddings, self.embeddings)
                print(f"[Advanced RAG] Successfully cached OpenAI dense vector index.")
            except Exception as e:
                print(f"[Advanced RAG] Dense API notice ({e}). Native Vector Engine active.")
        else:
            print(f"[Advanced RAG] Local Sublinear Vector Engine ready ({len(self.chunks)} agricultural chunks indexed).")

        return True

    def retrieve_context(self, query, target_crop=None, top_k=3, _allow_crop_fallback=True):
        """
        Advanced Hybrid Retrieval:
        1. Metadata filtering by crop (ensures zero hallucination across crops)
        2. High-dimensional Cosine Similarity over Sublinear TF-IDF N-grams
        3. Dense Vector Similarity (if OpenAI embeddings active)
        4. Re-ranking by category coverage (symptoms, chemical, biological, preventative)
        """
        if not self.chunks:
            return []

        # Step 1: Detect target crop if not specified (only on initial pass)
        if target_crop is None and _allow_crop_fallback:
            query_lower = query.lower()
            crops_known = ["apple", "potato", "tomato", "corn", "maize", "grape", "pepper", "strawberry", "citrus", "orange", "peach", "cherry", "squash", "soybean"]
            for c in crops_known:
                if c in query_lower:
                    target_crop = c
                    break

        candidate_indices = []
        for idx, chunk in enumerate(self.chunks):
            chunk_crop = chunk.get("crop", "general")
            # Include if matching target crop or general agricultural pathology
            if target_crop and chunk_crop not in ["general", target_crop]:
                continue
            candidate_indices.append(idx)

        if not candidate_indices:
            candidate_indices = list(range(len(self.chunks)))

        # Step 2: Vector Similarity calculation
        scores = {}
        if self.tfidf_vectorizer and self.tfidf_matrix is not None:
            try:
                from sklearn.metrics.pairwise import cosine_similarity
                query_vec = self.tfidf_vectorizer.transform([query])
                sims = cosine_similarity(query_vec, self.tfidf_matrix)[0]
                for idx in candidate_indices:
                    scores[idx] = float(sims[idx])
            except Exception as e:
                print(f"[Advanced RAG] TF-IDF search notice: {e}")

        # Blend with dense embeddings if available
        if self.embeddings is not None and self.client:
            try:
                resp = self.client.embeddings.create(model="text-embedding-3-small", input=[query])
                q_emb = np.array(resp.data[0].embedding, dtype=np.float32)
                dense_sims = np.dot(self.embeddings, q_emb)
                for idx in candidate_indices:
                    dense_score = float(dense_sims[idx])
                    scores[idx] = scores.get(idx, 0.0) * 0.5 + dense_score * 0.5
            except Exception:
                pass

        # Step 3: Rank candidate chunks
        sorted_indices = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        retrieved = []
        for idx, score in sorted_indices[:top_k]:
            if score > 0.05:  # threshold
                retrieved.append({
                    "chunk": self.chunks[idx],
                    "score": round(score, 4)
                })

        # Fallback to general search if metadata filtering was overly restrictive
        if not retrieved and target_crop and _allow_crop_fallback:
            return self.retrieve_context(query, target_crop=None, top_k=top_k, _allow_crop_fallback=False)

        return retrieved

    def _resolve_lang_code(self, language: str) -> str:
        if not language:
            return "en"
        clean = language.strip().lower()
        if clean in LANGUAGE_CODES:
            return LANGUAGE_CODES[clean]
        # Handle labels like "Hindi - हिन्दी" or "Spanish (Español)"
        first_token = re.split(r"[\s\-–(/]+", clean)[0]
        if first_token in LANGUAGE_CODES:
            return LANGUAGE_CODES[first_token]
        if len(clean) in (2, 3) and clean.isalpha():
            return clean
        return ""

    def _translate_text(self, text: str, target_language: str) -> str | None:
        """Translate text into any target language via lightweight online fallback, preserving <b> tags."""
        if not text or not target_language or target_language.strip().lower() == "english":
            return text
        lang_code = self._resolve_lang_code(target_language)
        if not lang_code or lang_code == "en":
            return None

        cache_key = (text, lang_code)
        if cache_key in self._translation_cache:
            return self._translation_cache[cache_key]

        try:
            resp = requests.get(
                "https://translate.googleapis.com/translate_a/single",
                params={"client": "gtx", "sl": "en", "tl": lang_code, "dt": "t", "q": text},
                timeout=4.0,
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            if not isinstance(data, list) or not data[0]:
                return None
            translated = "".join(seg[0] for seg in data[0] if seg and seg[0])
            # Normalize any spacing introduced inside <b> / </b> tags by machine translation
            translated = re.sub(r"<\s*b\s*>", "<b>", translated, flags=re.IGNORECASE)
            translated = re.sub(r"<\s*/\s*b\s*>", "</b>", translated, flags=re.IGNORECASE)
            if translated.strip():
                self._translation_cache[cache_key] = translated
                return translated
        except Exception as e:
            print(f"[advisor] Online translation fallback notice ({target_language}): {e}")
        return None

    def translate_ui_bundle(self, texts: dict, target_language: str) -> dict:
        """Translate a dictionary of short UI strings into any requested language."""
        if not texts or not target_language or target_language.strip().lower() == "english":
            return texts
        lang_code = self._resolve_lang_code(target_language)
        if not lang_code or lang_code == "en":
            return texts

        keys = list(texts.keys())
        # Strip HTML icons before translating plain UI labels
        plain_vals = [re.sub(r"<[^>]+>", "", str(texts[k])).strip() for k in keys]
        joined = "\n|||\n".join(plain_vals)
        translated_joined = self._translate_text(joined, target_language)
        if not translated_joined:
            return texts

        parts = [p.strip() for p in re.split(r"\|\|\|", translated_joined)]
        if len(parts) != len(keys):
            return texts

        out = {}
        for k, orig, trans in zip(keys, [texts[k] for k in keys], parts):
            # Re-attach leading <i>...</i> icon if present in original
            icon_match = re.match(r"^(\s*<i[^>]*></i>\s*)", str(orig))
            prefix = icon_match.group(1) if icon_match else ""
            out[k] = f"{prefix}{trans}" if trans else orig
        return out

    def _translate_advice_payload(self, payload: dict, target_language: str) -> dict | None:
        """Translate all human-readable fields of an advice dict to target_language."""
        if not target_language or target_language.strip().lower() == "english":
            return payload
        lang_code = self._resolve_lang_code(target_language)
        if not lang_code or lang_code == "en":
            return None

        fields = [
            "overview", "diagnostic_procedure", "chemical",
            "biological", "preventative", "advice",
            "severity_level", "pathogen_type", "recovery_timeline",
        ]
        delimiter = "\n###SECTION###\n"
        combined = delimiter.join(str(payload.get(f, "")) for f in fields)
        translated_combined = self._translate_text(combined, target_language)
        if not translated_combined:
            return None

        parts = re.split(r"\n?###\s*SECTION\s*###\n?", translated_combined)
        if len(parts) != len(fields):
            # Fallback: translate key fields individually
            translated = dict(payload)
            for f in fields:
                val = str(payload.get(f, ""))
                tr = self._translate_text(val, target_language) if val else val
                if tr is None:
                    return None
                translated[f] = tr
            return translated

        translated = dict(payload)
        for f, part in zip(fields, parts):
            translated[f] = part.strip()
        return translated

    def get_treatment_advice(self, disease_name, confidence, language="English"):
        """Get structured elaborative diagnostic & treatment recommendations — OOD -> Cache -> RAG+LLM -> DiseaseKB+Translator fallback."""
        clean_disease_name = disease_name.replace("___", " - ").replace("_", " ")
        req_lang = (language or "English").strip()

        # Check for OOD / Safety Fallbacks
        lower_name = clean_disease_name.lower()
        if (
            "non-plant" in lower_name
            or "not a crop leaf" in lower_name
            or "not a specialized plant" in lower_name
            or "uncertain" in lower_name
            or "unknown" in lower_name
        ):
            base_ood = {
                "overview": f"Anomaly Detected: The uploaded image does not resemble a valid crop leaf ({clean_disease_name}).",
                "diagnostic_procedure": (
                    "<b>Step 1 — Retake Photo:</b> Center a single crop leaf filling 60–80% of the frame.\n"
                    "<b>Step 2 — Lighting:</b> Use diffused natural daylight without harsh shadows or flash glare.\n"
                    "<b>Step 3 — Re-Scan:</b> Upload the focused leaf image to unlock pathology diagnosis and cure protocols."
                ),
                "chemical": "N/A: No chemical treatment can be recommended for non-agricultural objects.",
                "biological": "N/A: Organic and biological controls only apply to botanical crops.",
                "preventative": "Guidance: Please upload a clear, high-resolution close-up photo of a crop leaf.",
                "advice": "To run a valid diagnosis, please submit leaf images for supported agricultural plants.",
                "pathogen_type": "Non-Plant / Anomaly",
                "severity_level": "N/A",
                "recovery_timeline": "N/A",
            }
            if req_lang.lower() != "english":
                translated_ood = self._translate_advice_payload(base_ood, req_lang)
                if translated_ood:
                    return translated_ood
                if req_lang.lower() == "hindi":
                    return {
                        "overview": f"असंगति पाई गई: छवि पौधे की पत्ती जैसी नहीं है ({clean_disease_name})।",
                        "diagnostic_procedure": "<b>चरण 1:</b> फसल के पत्ते की स्पष्ट, नजदीकी तस्वीर लें और पुनः अपलोड करें।",
                        "chemical": "अनुपलब्ध: गैर-कृषि वस्तुओं के लिए कोई रासायनिक नियंत्रण संभव नहीं है।",
                        "biological": "अनुपलब्ध: जैविक उपचार केवल फसलों और पौधों पर लागू होते हैं।",
                        "preventative": "सलाह: कृपया पौधे की पत्ती की एक स्पष्ट, निकट से खींची गई तस्वीर अपलोड करें।",
                        "advice": "निदान चलाने के लिए केवल कृषि पौधों की पत्तियों की छवियां अपलोड करें।",
                        "pathogen_type": "गैर-पौधा / असंगति",
                        "severity_level": "N/A",
                        "recovery_timeline": "N/A",
                    }
            return base_ood

        # ── 1. PRE-COMPUTED CACHE LOOKUP (<2ms, exact language + modern schema only) ──
        _t0 = time.perf_counter()
        for _key in [disease_name, clean_disease_name]:
            if _key in self._advice_cache:
                lang_data = self._advice_cache[_key]
                # Only hit exact requested language AND modern schema (must have diagnostic_procedure)
                cached = lang_data.get(req_lang)
                if cached and "diagnostic_procedure" in cached and "spray_formula" in cached:
                    result = dict(cached)
                    # Inject actual confidence score instead of static 90.0%
                    if "overview" in result:
                        result["overview"] = re.sub(
                            r"(Confidence(?: Score)?:\s*<b>)[\d.]+%(</b>)",
                            rf"\g<1>{confidence:.1f}%\g<2>",
                            result["overview"],
                        )
                    _ms = (time.perf_counter() - _t0) * 1000
                    print(f"Cache HIT: '{_key}' [{req_lang}] in {_ms:.2f}ms")
                    return result

        # ── 2. RAG search ─────────────────────────────────────────────────
        context_str = ""
        rag_sources = []
        retrieved_items = self.retrieve_context(clean_disease_name, top_k=2)
        if retrieved_items:
            rag_sources = list(dict.fromkeys(item["chunk"]["source"] for item in retrieved_items))
            context_chunks = [f"[Source: {item['chunk']['source']}] {item['chunk']['text']}" for item in retrieved_items]
            context_str = "\n\n".join(context_chunks)
            print(f"RAG context retrieved for '{clean_disease_name}': {len(retrieved_items)} chunks.")

        # ── 3. Base 38-class Disease Knowledge Entry (also used for structured fields & offline fallback) ──
        base_entry = get_disease_entry(disease_name, confidence)
        if rag_sources:
            base_entry["rag_sources"] = rag_sources

        # ── 4. Call OpenAI when configured, else DiseaseKB + Universal Translator ──
        if self.client:
            try:
                system_prompt = (
                    "You are an expert AI Agronomist and Plant Pathologist assisting farmers. "
                    "Provide highly elaborate, step-by-step diagnostic verification and comprehensive treatment protocols for the diagnosed crop leaf condition. "
                    "If the leaf is 'healthy', state clearly that no disease is present and NO chemical fungicide is needed. "
                    "If viral or pest/mite, do NOT recommend fungicides; prescribe appropriate vector/mite/sanitation protocols. "
                    "CRITICAL: Use HTML bold tags <b>...</b> around key treatments, chemical names, precise spray dosages, pathogen names, and critical steps. "
                    "Respond with a JSON object containing:\n"
                    "{\n"
                    "  \"overview\": \"Elaborate pathology description, pathogen name, symptoms, environmental triggers, and yield risk.\",\n"
                    "  \"diagnostic_procedure\": \"6-step elaborative procedure: <b>Step 1 — Visual & Field Inspection:</b> ...\\n<b>Step 2 — Differential Check & Stage Triage:</b> ...\\n<b>Step 3 — Immediate Isolation & Sanitation:</b> ...\\n<b>Step 4 — Targeted Therapeutic Application:</b> ...\\n<b>Step 5 — Biological & Canopy Support:</b> ...\\n<b>Step 6 — Day 7–14 Follow-Up Verification:</b> ...\",\n"
                    "  \"chemical\": \"Comprehensive chemical/vector treatments with exact dosages per liter & acre in BOLD.\",\n"
                    "  \"biological\": \"Detailed organic and biological controls with concentrations and pruning rules in BOLD.\",\n"
                    "  \"preventative\": \"Cultural practices, field hygiene, drip irrigation, and nutrition guidance in BOLD.\",\n"
                    "  \"advice\": \"Immediate concise summary action for the farmer.\",\n"
                    "  \"severity_level\": \"None (Healthy) | Moderate | High | Critical\",\n"
                    "  \"pathogen_type\": \"Fungal | Oomycete | Bacterial | Viral | Pest / Mite | Healthy\",\n"
                    "  \"recovery_timeline\": \"Short expected recovery window\"\n"
                    "}\n"
                    f"Generate ALL JSON text values natively in the selected language: {req_lang}. "
                    "Ensure natural, accurate agricultural terminology for a local farmer."
                )

                user_prompt = f"Diagnosed Crop & Condition: {clean_disease_name}\nModel Confidence Score: {confidence:.2f}%\n"
                if context_str:
                    user_prompt += f"\nRelevant Agricultural Database Reference Context:\n{context_str}\n\nIncorporate this agronomic context accurately."

                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.3,
                )

                advice_json = json.loads(response.choices[0].message.content)
                # Preserve structured metadata required by frontend spray calculator & badges
                advice_json.setdefault("spray_formula", base_entry["spray_formula"])
                advice_json.setdefault("pathogen", base_entry["pathogen"])
                advice_json.setdefault("pathogen_type", base_entry["pathogen_type"])
                advice_json.setdefault("severity_level", base_entry["severity_level"])
                advice_json.setdefault("recovery_timeline", base_entry["recovery_timeline"])
                advice_json.setdefault("diagnostic_procedure", base_entry["diagnostic_procedure"])
                if rag_sources:
                    advice_json["rag_sources"] = rag_sources
                return advice_json
            except Exception as e:
                print(f"OpenAI API error: {e}. Falling back to Knowledge Base + Translator.")

        # Offline / Non-LLM Path: English direct or Translated into ANY language
        if req_lang.lower() == "english":
            return base_entry

        translated = self._translate_advice_payload(base_entry, req_lang)
        if translated:
            return translated

        # Final offline-without-internet fallback (native Indian script templates + pathogen metadata)
        return self._get_offline_native_fallback(clean_disease_name, confidence, req_lang, base_entry)

    def chat_about_disease(self, disease_name, chat_history, user_message, language="English"):
        """Conversational Q&A about the diagnosed crop disease (LLM + RAG/KB offline fallback)."""
        clean_disease_name = disease_name.replace("___", " - ").replace("_", " ")
        req_lang = (language or "English").strip()

        # Retrieve RAG context first so both online LLM and offline fallback can cite it
        context_str = ""
        rag_sources = []
        retrieved_items = self.retrieve_context(f"{user_message} {clean_disease_name}", top_k=2)
        if retrieved_items:
            rag_sources = list(dict.fromkeys(item["chunk"]["source"] for item in retrieved_items))
            context_chunks = [f"[Source: {item['chunk']['source']}] {item['chunk']['text']}" for item in retrieved_items]
            context_str = "\n\n".join(context_chunks)

        if self.client:
            try:
                system_prompt = (
                    f"You are a helpful AI Agronomist chatbot. The farmer's crop was diagnosed with '{clean_disease_name}'. "
                    "Answer the farmer's question friendly, thoroughly, and practically. Use bold text for key dosages and product names. "
                    f"Respond in the language: {req_lang}."
                )
                if context_str:
                    system_prompt += (
                        f"\nUse this local document reference context to answer the question: \n{context_str}\n"
                        "At the end of your response, cite the source file names you used, e.g. '(Source: filename)'."
                    )

                messages = [{"role": "system", "content": system_prompt}]
                for msg in chat_history[-6:]:
                    role = "user" if msg["sender"] == "user" else "assistant"
                    messages.append({"role": role, "content": msg["text"]})
                messages.append({"role": "user", "content": user_message})

                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    temperature=0.5,
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"Chat completion error: {e}. Falling back to RAG+KB offline advisor.")

        # Smart RAG + DiseaseKB Offline Chat Fallback (works without OpenAI!)
        entry = get_disease_entry(disease_name, 95.0)
        q = (user_message or "").lower()

        if any(w in q for w in ["spray", "chemical", "fungicide", "bactericide", "dosage", "dose", "medicine", "pesticide", "miticide", "दवा", "छिड़काव"]):
            reply = f"<b>Chemical & Dosage Guidance for {clean_disease_name}:</b>\n{entry['chemical']}"
        elif any(w in q for w in ["organic", "neem", "bio", "natural", "home", "जैविक", "नीम"]):
            reply = f"<b>Organic & Biological Guidance for {clean_disease_name}:</b>\n{entry['biological']}"
        elif any(w in q for w in ["step", "diagnos", "procedure", "how", "symptom", "check", "confirm", "लक्षण", "कैसे"]):
            reply = f"<b>Diagnostic & Treatment Procedure for {clean_disease_name}:</b>\n{entry['diagnostic_procedure']}"
        elif any(w in q for w in ["prevent", "water", "irrigat", "soil", "spread", "next", "रोकथाम", "बचाव"]):
            reply = f"<b>Prevention & Field Care for {clean_disease_name}:</b>\n{entry['preventative']}"
        elif any(w in q for w in ["time", "recover", "days", "long", "cure", "कब"]):
            reply = f"<b>Expected Recovery & Severity ({clean_disease_name}):</b>\nSeverity: <b>{entry['severity_level']}</b> | Recovery Window: <b>{entry['recovery_timeline']}</b>\n\n{entry['advice']}"
        else:
            reply = (
                f"<b>Agronomy Summary for {clean_disease_name} ({entry['pathogen']}):</b>\n"
                f"{entry['advice']}\n\n"
                f"{entry['diagnostic_procedure']}"
            )

        if rag_sources:
            reply += f"\n\n<small>(Source: {', '.join(rag_sources)})</small>"

        if req_lang.lower() != "english":
            translated_reply = self._translate_text(reply, req_lang)
            if translated_reply:
                return translated_reply

        return reply

    def _get_offline_native_fallback(self, disease_name, confidence, language, base_entry):
        """Strict offline (no-internet + no-LLM) native fallback with accurate healthy/pathogen handling."""
        lang_lower = (language or "english").strip().lower()
        is_healthy = "healthy" in disease_name.lower()
        chem_name = base_entry["spray_formula"]["chemical_name"]

        offline_templates = {
            "hindi": (
                f"<b>पौधा स्वस्थ है:</b> <b>{disease_name}</b> (विश्वास: <b>{confidence:.1f}%</b>)। कोई रोग संक्रमण नहीं पाया गया।",
                f"<b>रोग निदान:</b> <b>{disease_name}</b> — रोगजनक: <b>{base_entry['pathogen']}</b> (विश्वास: <b>{confidence:.1f}%</b>)।",
                "फसल स्वस्थ है — रासायनिक छिड़काव न करें।",
                f"संक्रमित पत्तियां हटाएं और निर्धारित उपचार ({chem_name}) अपनाएं।",
            ),
            "bengali": (
                f"<b>গাছটি সুস্থ:</b> <b>{disease_name}</b> (নিশ্চয়তা: <b>{confidence:.1f}%</b>)। কোনো রোগ পাওয়া যায়নি।",
                f"<b>রোগ নির্ণয়:</b> <b>{disease_name}</b> — জীবাণু: <b>{base_entry['pathogen']}</b> (নিশ্চয়তা: <b>{confidence:.1f}%</b>)।",
                "ফসল সুস্থ আছে — রাসায়নিক স্প্রে করার প্রয়োজন নেই।",
                f"আক্রান্ত পাতা সরান এবং প্রস্তাবিত চিকিৎসা ({chem_name}) প্রয়োগ করুন।",
            ),
            "telugu": (
                f"<b>మొక్క ఆరోగ్యంగా ఉంది:</b> <b>{disease_name}</b> (నమ్మకం: <b>{confidence:.1f}%</b>). వ్యాధి లక్షణాలు లేవు.",
                f"<b>వ్యాధి నిర్ధారణ:</b> <b>{disease_name}</b> — కారకం: <b>{base_entry['pathogen']}</b> (నమ్మకం: <b>{confidence:.1f}%</b>).",
                "పంట ఆరోగ్యంగా ఉంది — రసాయన పిచికారీ అవసరం లేదు.",
                f"సోకిన ఆకులను తొలగించి, సూచించిన చికిత్స ({chem_name}) పాటించండి.",
            ),
            "tamil": (
                f"<b>பயிர் ஆரோக்கியமாக உள்ளது:</b> <b>{disease_name}</b> (நம்பிக்கை: <b>{confidence:.1f}%</b>). நோய் இல்லை.",
                f"<b>நோய் கண்டறிதல்:</b> <b>{disease_name}</b> — காரணி: <b>{base_entry['pathogen']}</b> (நம்பிக்கை: <b>{confidence:.1f}%</b>).",
                "பயிர் நலமாக உள்ளது — ரசாயன தெளிப்பு தேவையில்லை.",
                f"பாதிக்கப்பட்ட இலைகளை அகற்றி, பரிந்துரைக்கப்பட்ட சிகிச்சை ({chem_name}) அளிக்கவும்.",
            ),
            "gujarati": (
                f"<b>છોડ સ્વસ્થ છે:</b> <b>{disease_name}</b> (વિશ્વાસ: <b>{confidence:.1f}%</b>). કોઈ રોગ મળ્યો નથી.",
                f"<b>રોગ નિદાન:</b> <b>{disease_name}</b> — રોગકારક: <b>{base_entry['pathogen']}</b> (વિશ્વાસ: <b>{confidence:.1f}%</b>).",
                "પાક સ્વસ્થ છે — રાસાયણિક છંટકાવની જરૂર નથી.",
                f"રોગગ્રસ્ત પાંદડા દૂર કરો અને સૂચવેલ સારવાર ({chem_name}) અપનાવો.",
            ),
            "spanish": (
                f"<b>Planta Saludable:</b> <b>{disease_name}</b> (Confianza: <b>{confidence:.1f}%</b>). Sin signos de patógenos.",
                f"<b>Diagnóstico de Enfermedad:</b> <b>{disease_name}</b> — Patógeno: <b>{base_entry['pathogen']}</b> (Confianza: <b>{confidence:.1f}%</b>).",
                "Hoja sana — omita fungicidas químicos y mantenga monitoreo preventivo.",
                f"Pode las hojas afectadas y aplique el control recomendado ({chem_name}).",
            ),
            "french": (
                f"<b>Plante Saine :</b> <b>{disease_name}</b> (Confiance : <b>{confidence:.1f}%</b>). Aucune infection détectée.",
                f"<b>Diagnostic Pathologique :</b> <b>{disease_name}</b> — Agent : <b>{base_entry['pathogen']}</b> (Confiance : <b>{confidence:.1f}%</b>).",
                "Feuille saine — aucun fongicide requis.",
                f"Retirez les feuilles touchées et appliquez le traitement ciblé ({chem_name}).",
            ),
            "arabic": (
                f"<b>النبات سليم:</b> <b>{disease_name}</b> (الثقة: <b>{confidence:.1f}%</b>). لا توجد عدوى مرضية.",
                f"<b>تشخيص المرض:</b> <b>{disease_name}</b> — المسبب: <b>{base_entry['pathogen']}</b> (الثقة: <b>{confidence:.1f}%</b>).",
                "الورقة سليمة — لا حاجة لرش المبيدات الفطرية.",
                f"أزل الأوراق المصابة وطبق العلاج الموصى به ({chem_name}).",
            ),
        }

        alias_map = {
            "marathi": "hindi", "nepali": "hindi", "sanskrit": "hindi",
            "maithili": "hindi", "dogri": "hindi", "bodo": "hindi",
            "assamese": "bengali",
        }
        key = alias_map.get(lang_lower, lang_lower)
        tpl = offline_templates.get(key)
        if not tpl:
            return base_entry

        healthy_ov, disease_ov, healthy_adv, disease_adv = tpl
        if is_healthy:
            return {
                **base_entry,
                "overview": healthy_ov,
                "chemical": f"<b>{healthy_adv}</b>\n\n{base_entry['chemical']}",
                "advice": healthy_adv,
            }
        return {
            **base_entry,
            "overview": f"{disease_ov}\n\n{base_entry['overview']}",
            "advice": disease_adv,
        }
