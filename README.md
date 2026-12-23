# CT, MA & RI Healthcare Encounter Insights (Tableau + AWS Bedrock KB + Gemini RAG)

An executive analytics portfolio project pairing a multi-state Tableau encounter-duration study (2020–2026 across **CT**, **MA**, and **RI**) with a local **Streamlit** Retrieval-Augmented Generation (RAG) assistant.

## Headline Empirical Finding
Shorter initial visits (**0–29 mins**) do **not** drive higher <10-day return rates. Across **CT**, **MA**, and **RI**, repeat return rates peak in longer duration buckets (**30–44 mins** and **45+ mins**).

## Interactive Dashboard (Tableau Public)

Explore the full multi-state encounter-duration visuals and `FIXED` LOD calculations directly on Tableau Public:

[![CT, MA & RI Encounter Dashboard](tableau/Initial Visit Duration vs. Repeat Return Rates Across CT, MA & RI _ 2020–2026.png)](https://public.tableau.com/views/TSPPortfolio_tableau/InitialVisitDurationvs_RepeatReturnRatesAcrossCTMARI20202026?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

- [Open the live dashboard on Tableau Public](https://public.tableau.com/views/TSPPortfolio_tableau/InitialVisitDurationvs_RepeatReturnRatesAcrossCTMARI20202026?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

## Architecture Overview
- **Data Generation & Lakehouse:** Synthea synthetic encounter data → **Amazon S3** (
ag-corpus/current/), **AWS Glue**, and **Amazon Athena** (portfolio_lakehouse.hc_encounter_analytics_gold)
- **Retrieval Layer:** **Amazon Bedrock Managed Knowledge Base** (NOVEAD2NPG, us-east-1) queried via oto3 using managedSearchConfiguration
- **Generation Layer:** **Google Gemini** (gemini-3.5-flash-lite via google-genai, with automatic interactions.create fallback if needed)
- **User Interface:** Local **Streamlit** chat app (pp.py) with starter prompts and expandable **View Retrieved Sources** citations (filename, relevance score, and chunk excerpt)

## Project Structure
```text
├── .env.example          # Template for required environment variables
├── .gitignore            # Keeps .env and local caches out of Git
├── app.py                # Streamlit RAG chat interface
├── requirements.txt      # Python dependencies
├── README.md             # Project documentation
├── tableau/              # Packaged workbook (.twbx) and dashboard screenshot
└── docs/
    └── architecture_and_build_log.md
```

## Documentation
- [Architecture & Build Log (AWS Lakehouse, Validation & Python EDA)](docs/architecture_and_build_log.md)
- [AI Agent Build Log (Bedrock KB, Gemini Routing & Streamlit)](docs/ai_agent_build_log.md)

## Quick Start (Run Locally)

### 1. Install Dependencies
\\\powershell
python -m pip install -r requirements.txt
\\\

### 2. Configure Environment Variables
Copy .env.example to .env and fill in your credentials:
\\\env
AWS_REGION=us-east-1
BEDROCK_KB_ID=NOVEAD2NPG
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL_ID=gemini-3.5-flash-lite
\\\

Make sure your local AWS CLI credentials are configured (ws configure) with permission to call edrock-agent-runtime:Retrieve on your Knowledge Base.

### 3. Launch the App
\\\powershell
python -m streamlit run app.py
\\\
Your browser will open automatically to http://localhost:8501.

## Grounded Knowledge Base Corpus
The Bedrock Knowledge Base indexes four curated Markdown artifacts (plus companion .metadata.json sidecars) stored in S3 under 
ag-corpus/current/:
- executive_summary.md — Headline findings and stakeholder takeaways
- state_and_bucket_metrics.md — State-level (CT, MA, RI) and duration-bucket return metrics
- methodology_and_lods.md — Tableau FIXED Level of Detail (LOD) logic and aggregation methodology
- caveats_and_limitations.md — Data scope, synthetic dataset notes, and analytical caveats

## Security Notes
- **Never commit .env** or live API keys to version control.
- Use .env.example for public sharing and rotate any key that has been exposed in screenshots or logs.
