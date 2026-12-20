import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv
from google import genai
import streamlit as st

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
KB_ID = os.getenv("BEDROCK_KB_ID", "NOVEAD2NPG")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL_ID = os.getenv("GEMINI_MODEL_ID", "gemini-2.5-flash")

agent_client = boto3.client("bedrock-agent-runtime", region_name=AWS_REGION)

if not GEMINI_API_KEY:
    gemini_client = None
else:
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)


def ask_knowledge_base(question: str, top_k: int = 4):
    """Retrieve grounded chunks from Bedrock KB and generate an answer with Gemini."""
    if not KB_ID:
        raise ValueError("Missing BEDROCK_KB_ID in environment or .env.")
    if not gemini_client:
        raise ValueError("Missing GEMINI_API_KEY in environment or .env.")

    # 1. Retrieve grounded chunks from Amazon Bedrock Managed KB
    retrieval = agent_client.retrieve(
        knowledgeBaseId=KB_ID,
        retrievalQuery={"text": question},
        retrievalConfiguration={"managedSearchConfiguration": {}},
    )
    results = retrieval.get("retrievalResults", [])[:top_k]

    context_blocks = []
    sources = []
    for item in results:
        text = item.get("content", {}).get("text", "")
        uri = (
            item.get("location", {})
            .get("s3Location", {})
            .get("uri", "Unknown source")
        )
        filename = uri.split("/")[-1] if uri else "Unknown source"
        score = round(float(item.get("score", 0.0)), 3)

        context_blocks.append(f"\n{text}")
        sources.append({"file": filename, "score": score, "excerpt": text})

    context_text = (
        "\n\n---\n\n".join(context_blocks)
        if context_blocks
        else "No matching chunks returned from the Knowledge Base."
    )

    prompt = (
        "You are an executive analytics assistant for the CT, MA & RI healthcare "
        "encounter study. Answer the user's question concisely and accurately using "
        "ONLY the retrieved context below. Always cite the source filenames when "
        "stating metrics, and state clearly if the context does not contain the answer.\n\n"
        f"Retrieved Context:\n{context_text}\n\n"
        f"Question: {question}"
    )

    # 2. Generate grounded answer using Gemini
    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL_ID,
        contents=prompt,
    )
    answer = response.text or "No response text was returned by Gemini."
    return answer, sources


# --- Streamlit Page Config ---
st.set_page_config(
    page_title="CT, MA & RI Encounter Insights Assistant",
    layout="wide",
)

st.title("CT, MA & RI Encounter Insights Assistant")
st.caption(
    "Ask plain-English questions about repeat visit rates, duration buckets, "
    "LOD logic, or data caveats. Answers are grounded strictly in verified Athena/S3 artifacts."
)

st.info(
    "**Headline Empirical Finding:** Shorter initial visits (0–29 mins) do *not* "
    "drive higher <10-day return rates. Across CT, MA, and RI, repeat return rates "
    "peak in longer duration buckets (30–44 mins and 45+ mins)."
)

# --- Sidebar Controls ---
with st.sidebar:
    st.header("RAG Configuration")
    st.text_input("AWS Region", value=AWS_REGION, disabled=True)
    st.text_input("Bedrock KB ID", value=KB_ID, disabled=True)
    st.text_input("Gemini Model", value=GEMINI_MODEL_ID, disabled=True)
    top_k = st.slider("Retrieved chunks (top_k)",
                      min_value=1, max_value=8, value=4)

    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- Starter Prompts ---
starter_prompts = [
    "Do shorter initial visits (0–29 mins) drive higher <10-day return rates?",
    "How does the FIXED LOD logic prevent patient duplication?",
    "What are the main limitations and caveats of this dataset?",
]

st.markdown("**Try asking:**")
cols = st.columns(len(starter_prompts))
selected_starter = None
for col, prompt_text in zip(cols, starter_prompts):
    if col.button(prompt_text, use_container_width=True):
        selected_starter = prompt_text

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander(f"View Retrieved Sources ({len(msg['sources'])} chunks)"):
                for s in msg["sources"]:
                    st.markdown(
                        f"**`{s['file']}`** *(relevance: {s['score']})*")
                    excerpt = s["excerpt"]
                    st.caption(excerpt[:400] +
                               ("..." if len(excerpt) > 400 else ""))

# --- Chat Input ---
typed_prompt = st.chat_input("Ask about CT, MA & RI encounter metrics...")
active_prompt = selected_starter or typed_prompt

if active_prompt:
    st.session_state.messages.append(
        {"role": "user", "content": active_prompt})
    with st.chat_message("user"):
        st.markdown(active_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving grounded context from Amazon Bedrock KB..."):
            try:
                answer, sources = ask_knowledge_base(active_prompt, top_k)
                st.markdown(answer)
                if sources:
                    with st.expander(f"View Retrieved Sources ({len(sources)} chunks)"):
                        for s in sources:
                            st.markdown(
                                f"**`{s['file']}`** *(relevance: {s['score']})*")
                            excerpt = s["excerpt"]
                            st.caption(
                                excerpt[:400] +
                                ("..." if len(excerpt) > 400 else "")
                            )
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "sources": sources}
                )
            except (ClientError, BotoCoreError) as e:
                st.error(
                    f"AWS Bedrock error: {e}\n\n"
                    "Verify your AWS credentials (`aws configure`), `BEDROCK_KB_ID`, "
                    f"and KB access in `{AWS_REGION}`."
                )
            except Exception as e:
                st.error(
                    f"Generation/app error: {e}\n\n"
                    "Check `GEMINI_API_KEY` in `.env` and confirm `google-genai` is installed."
                )
