# CT, MA & RI Encounter Insights Assistant — AI Agent Architecture & Build Log

## Project Scope
- **Goal:** Provide a grounded, recruiter-ready Streamlit Q&A assistant on top of the CT, MA & RI encounter study (2020–2026) without manual S3/Athena querying.
- **Core Capabilities:**
  - **Semantic Retrieval:** Queries Amazon Bedrock Managed Knowledge Base (NOVEAD2NPG) over curated Markdown artifacts and .metadata.json sidecars.
  - **Grounded Synthesis:** Generates concise answers strictly from retrieved chunks with filenames, relevance scores, and expandable excerpts.
  - **Interactive Controls:** Starter prompts, adjustable 	op_k chunk slider, and chat history reset.

---

## 1. Corpus Preparation & Knowledge Base Sync
- Authored grounded Markdown documents in S3 (ag-corpus/current/): executive_summary.md, state_and_bucket_metrics.md, methodology_and_lods.md, and caveats_and_limitations.md with companion .metadata.json files.
- Synced the corpus into Amazon Bedrock Knowledge Base NOVEAD2NPG (us-east-1) and verified chunk retrieval via terminal and console tests.
- *Troubleshooting note:* Managed Knowledge Bases rejected ectorSearchConfiguration in etrieve(); switched to managedSearchConfiguration: {}.

## 2. Local App Setup & Environment Configuration
- Built pp.py, equirements.txt, .env.example, and .gitignore (keeping .env out of Git).
- Loaded environment variables with python-dotenv (AWS_REGION, BEDROCK_KB_ID, GEMINI_API_KEY, GEMINI_MODEL_ID) and verified dependencies with python -m pip.

## 3. Generation Routing, Quotas & Fallbacks
- Hit a daily token quota throttle (ThrottlingException) on mazon.nova-pro-v1:0 and Nova cross-region profiles during Converse calls.
- Kept Bedrock KB for retrieval and routed generation to Google Gemini (google-genai), resolving model availability/formatting errors (404 on gemini-2.5-flash, 400 on model-name formatting) by normalizing GEMINI_MODEL_ID and adding an interactions.create fallback.

## 4. Verification & Portfolio Integration
- Verified all starter prompts in python -m streamlit run app.py and confirmed **View Retrieved Sources** displays expected filenames and scores.
- Linked from README.md alongside the Tableau Public dashboard and docs/architecture_and_build_log.md.
