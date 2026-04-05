"""Email Automation — Streamlit Web UI.

Run: streamlit run examples/email_automation/ui.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
from app import EmailPipeline, ClassificationResult
from forge.components.gmail_client import EmailMessage

st.set_page_config(page_title="Email Automation", page_icon="📧", layout="wide")
st.title("📧 Email Automation Pipeline")
st.caption("Classify emails automatically: invoice, support, newsletter, spam.")

# Initialize
if "pipeline" not in st.session_state:
    st.session_state.pipeline = EmailPipeline()
if "results" not in st.session_state:
    st.session_state.results = []

pipeline = st.session_state.pipeline

# Sidebar
with st.sidebar:
    st.header("Settings")
    mode = st.radio("Mode", ["Demo Data", "Gmail (requires credentials)"])
    if st.button("Reset Results"):
        st.session_state.results = []
        st.rerun()

# Demo emails
SAMPLE_EMAILS = [
    EmailMessage(id="1", subject="Invoice #1234 - Payment Due $500", body="Please pay invoice #1234 for $500 by end of month.", sender="billing@acme.com", date="2026-04-05"),
    EmailMessage(id="2", subject="Help! API returning 500 errors", body="I'm getting internal server errors when calling the /users endpoint. Attached logs.", sender="dev@client.com", date="2026-04-05"),
    EmailMessage(id="3", subject="Weekly Tech Digest", body="Top stories this week. Unsubscribe from this newsletter.", sender="news@techweekly.com", date="2026-04-05"),
    EmailMessage(id="4", subject="URGENT: Limited time offer!!!", body="Click here to claim your prize! Act now! Limited offer!", sender="promo@spam.com", date="2026-04-05"),
    EmailMessage(id="5", subject="Project milestone reached", body="Great news! The MVP is complete and ready for review.", sender="pm@team.com", date="2026-04-05"),
]

# Main
if st.button("Scan Inbox", type="primary"):
    with st.spinner("Processing emails..."):
        results = pipeline.process_batch(SAMPLE_EMAILS, dry_run=True)
        st.session_state.results = results

if st.session_state.results:
    # Stats
    cats = {}
    for r in st.session_state.results:
        cats[r.category] = cats.get(r.category, 0) + 1

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total", len(st.session_state.results))
    col2.metric("Invoices", cats.get("invoice", 0))
    col3.metric("Support", cats.get("support", 0))
    col4.metric("Spam", cats.get("spam", 0))

    st.divider()

    # Results table
    CATEGORY_COLORS = {"invoice": "🟢", "support": "🔵", "newsletter": "⚪", "spam": "🔴", "other": "⚫"}

    for r in st.session_state.results:
        icon = CATEGORY_COLORS.get(r.category, "⚫")
        col1, col2, col3 = st.columns([1, 3, 2])
        col1.write(f"{icon} **{r.category.upper()}**")
        col2.write(r.subject)
        col3.write(f"Action: `{r.action}`")

    # Chart
    st.divider()
    st.bar_chart(cats)
else:
    st.info("Click 'Scan Inbox' to process demo emails.")
