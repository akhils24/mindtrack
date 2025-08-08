import streamlit as st
import csv
from datetime import datetime
import os

# Function to save journal entry
def save_journal(name, emotion, content, filename='journal_entries.csv'):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([now, name, emotion, content])
    st.write(f"✅ Entry saved for {name} at {now}")
    st.write(f"📄 File saved at: `{os.path.abspath(filename)}`")

# Streamlit App
st.title("📝 AI Journal")

with st.form("journal_form"):
    name = st.text_input("Your Name")
    journal_entry = st.text_area("What's on your mind?")
    submitted = st.form_submit_button("Save Journal Entry")

# Handle submission
if submitted:
    if name and journal_entry:
        top_emotion = "neutral"  # Replace with actual emotion detection
        save_journal(name, top_emotion, journal_entry)
        st.success("✅ Your journal entry has been saved.")
    else:
        st.error("⚠️ Please enter both name and journal entry before saving.")
