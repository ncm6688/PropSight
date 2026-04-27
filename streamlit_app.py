import streamlit as st
from app.query import query

st.set_page_config(
    page_title="PropSight",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
  .block-container { padding-top: 2.25rem; padding-bottom: 3rem; max-width: 1100px; }
  /* Reduce Streamlit default padding in some themes */
  header[data-testid="stHeader"] { background: transparent; }

  .ps-hero {
    border: 1px solid rgba(255,255,255,0.08);
    background: linear-gradient(135deg, rgba(99,102,241,0.16), rgba(16,185,129,0.10));
    border-radius: 18px;
    padding: 22px 22px 18px 22px;
    margin-bottom: 18px;
  }
  .ps-title {
    font-size: 2rem;
    font-weight: 750;
    letter-spacing: -0.02em;
    margin: 0 0 2px 0;
  }
  .ps-subtitle {
    opacity: 0.85;
    margin: 0;
    font-size: 0.98rem;
  }
  .ps-card {
    border: 1px solid rgba(255,255,255,0.10);
    background: rgba(255,255,255,0.03);
    border-radius: 16px;
    padding: 16px 16px 14px 16px;
  }
  .ps-label {
    font-size: 0.8rem;
    font-weight: 650;
    opacity: 0.75;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 8px;
  }
  .ps-answer {
    font-size: 1.02rem;
    line-height: 1.55;
  }
  .ps-footnote {
    opacity: 0.7;
    font-size: 0.9rem;
  }
  /* Make buttons a bit more "product" */
  div.stButton > button {
    border-radius: 12px !important;
    padding: 0.55rem 0.85rem !important;
    font-weight: 650 !important;
  }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="ps-hero">
  <div class="ps-title">PropSight</div>
  <p class="ps-subtitle">Ask one real estate market question. Get a grounded answer with sources.</p>
</div>
""",
    unsafe_allow_html=True,
)

with st.form("ps_query_form", clear_on_submit=False):
    col_q, col_btn = st.columns([5, 1])
    with col_q:
        question = st.text_input(
            "Question",
            placeholder="e.g., What is the trend in Toronto condo market?",
            label_visibility="collapsed",
        )
    with col_btn:
        submitted = st.form_submit_button("Ask")

st.caption(
    "Tip: Keep it specific (market, city, timeframe). This app is **single-turn Q&A** to avoid multi-turn confusion."
)

if submitted:
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching knowledge base..."):
            result = query(question.strip())

        st.markdown('<div class="ps-card">', unsafe_allow_html=True)
        st.markdown('<div class="ps-label">Answer</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="ps-answer">{result["answer"]}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if "I don't have enough information" not in result["answer"]:
            sources = result.get("sources") or []
            if sources:
                st.write("")
                st.markdown('<div class="ps-card">', unsafe_allow_html=True)
                st.markdown('<div class="ps-label">Sources</div>', unsafe_allow_html=True)
                for s in sources:
                    st.markdown(f"- {s}")
                st.markdown("</div>", unsafe_allow_html=True)

        with st.expander("Show retrieved context (for debugging)"):
            contexts = result.get("contexts") or []
            if not contexts:
                st.caption("No context returned.")
            else:
                for i, c in enumerate(contexts, start=1):
                    st.markdown(f"**Chunk {i}**")
                    st.write(c)
                    st.divider()