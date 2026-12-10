"""Streamlit interface for creating and updating tickets."""

import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Mini Ticket Tracker", page_icon="🎫")
st.title("🎫 Mini Task/Ticket Tracker")
st.caption("Create tickets, track their priority, and move them through the workflow.")

with st.form("create_ticket", clear_on_submit=True):
    st.subheader("Create a ticket")
    title = st.text_input("Title", max_chars=200)
    description = st.text_area("Description", max_chars=2000)
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Create ticket")
    if submitted:
        if not title.strip():
            st.error("Title cannot be empty.")
        else:
            try:
                response = requests.post(f"{API_URL}/tickets", json={"title": title, "description": description, "priority": priority}, timeout=5)
                response.raise_for_status()
                st.success("Ticket created.")
                st.rerun()
            except requests.RequestException as exc:
                st.error(f"Could not create ticket: {exc}")

st.subheader("Tickets")
try:
    response = requests.get(f"{API_URL}/tickets", timeout=5)
    response.raise_for_status()
    tickets = response.json()
    if not tickets:
        st.info("No tickets yet. Create one above.")
    for ticket in tickets:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            col1.markdown(f"**#{ticket['id']} · {ticket['title']}**")
            col1.write(ticket["description"] or "No description")
            col1.caption(f"Priority: {ticket['priority']} · Created: {ticket['created_at']}")
            col2.write(ticket["status"].replace("_", " ").title())
            next_status = {"open": "in_progress", "in_progress": "done", "done": "open"}[ticket["status"]]
            label = "Reopen" if ticket["status"] == "done" else f"Move to {next_status.replace('_', ' ')}"
            if col2.button(label, key=f"advance_{ticket['id']}"):
                try:
                    updated = requests.patch(f"{API_URL}/tickets/{ticket['id']}", json={"status": next_status}, timeout=5)
                    updated.raise_for_status()
                    st.rerun()
                except requests.RequestException as exc:
                    st.error(f"Could not update ticket: {exc}")
except requests.RequestException as exc:
    st.error(f"Could not load tickets. Is the API running? ({exc})")
