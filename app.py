import numpy as np
import pandas as pd
import streamlit as st
import altair as alt
import re
import os
import csv
from datetime import datetime
from analyzer import analyze_feelings
from mood_tracker import save_mood, load_mood_history
from journal import get_journal_prompt, load_journal_history
from journal_emotion import detect_journal_emotions
import base64

def set_background(image_file):
    with open(image_file, "rb") as img_file:
        b64_string = base64.b64encode(img_file.read()).decode()

    page_bg_img = f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{b64_string}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: black !important;
    }}

    .main, .main * {{
        color: black !important;
    }}

    p {{ 
        color : black !important;    
    }}

    button p,#stSidebarContent label p {{ 
        color : white !important;    
    }}
    </style>
    """
    st.markdown(page_bg_img, unsafe_allow_html=True)

# Call this early in app.py
set_background("background.png") 


# Set page configuration
st.set_page_config(page_title="MindTrack – Mental Wellness AI", layout="centered")

# Sidebar navigation
page = st.sidebar.selectbox("Navigate", ["Home", "Journal History", "Journal Entry","Project Log"])

# ---------------------------- HOME PAGE ----------------------------
if page == "Home":
    st.title("🧠 Welcome to MindTrack")
    st.subheader("Understand and balance your mental and work life")

    # --- Form UI ---
    with st.form("onboarding_form"):
        name = st.text_input("Your Name")
        work_type = st.text_input("What kind of work are you doing?")
        pressure = st.slider("How much pressure do you feel right now?", 1, 10, 5)
        feelings = st.text_area("How are you feeling right now?", height=150)
        submitted = st.form_submit_button("Analyze")

    # --- Result Section ---
    if submitted:
        st.markdown("### 🧠 AI Mood Analysis")
        result = analyze_feelings(feelings)
        st.success(result)

        st.markdown("---")
        st.info("✅ Based on your response, we’ll help you manage stress and find balance.")

        # Save current mood
        save_mood(name, pressure, pressure)  # For now, mood = pressure

        # ------------------- Mood Tracker -------------------
        st.markdown("## 📈 Mood Tracker Overview")

        mood_data = load_mood_history()
        mood_data['date'] = pd.to_datetime(mood_data['date'])

        # Categorize mood
        def categorize_mood(p):
            if p <= 3:
                return "Relaxed 🧘"
            elif p <= 6:
                return "Moderate ☕"
            else:
                return "Stressed ⚠️"

        mood_data['mood_label'] = mood_data['mood'].apply(categorize_mood)

        # Show last 10 entries
        mood_data = mood_data.sort_values('date', ascending=False).head(20).sort_values('date')

        # Chart
        chart = alt.Chart(mood_data).mark_line(point=True).encode(
            x=alt.X('date:T', title='Date'),
            y=alt.Y('mood:Q', title='Pressure Level'),
            color=alt.Color('mood_label:N', title='Mood'),
            tooltip=['name', 'date', 'mood', 'mood_label']
        ).properties(
            width=600,
            height=300,
            title="Mood Variation Over Time"
        ).interactive()

        st.altair_chart(chart, use_container_width=True)

        # ------------------- Mood Feedback -------------------
        st.markdown("### 😌 Your Current Mood")
        if pressure <= 3:
            st.success("You're feeling relaxed today. Keep it up! 🧘‍♀️")
        elif pressure <= 6:
            st.info("You seem moderately stressed. A short break could help. ☕")
        else:
            st.warning("You're under high pressure. Take care of your mental health. ❤️‍🩹")

        # ------------------- Journaling Prompt -------------------

        # st.markdown("### 📔 Journaling Prompt")

        # # Extract top emotion from AI result
        # emotion_match = re.search(r"Emotion: ([\w\-]+)", result)
        # top_emotion = emotion_match.group(1).lower() if emotion_match else "neutral"

        # prompt = get_journal_prompt(top_emotion)
        # st.markdown(f"**Prompt based on your mood:** *{prompt}*")
        # with st.form("journal_form"):
        #     journal_entry = st.text_area("What's on your mind?")
        #     submitted = st.form_submit_button("Save Journal Entry")

        # if submitted:
        #     if name and journal_entry:
        #         save_journal(name, top_emotion, journal_entry)
        #         st.success("✅ Your journal entry has been saved.")
        #     else:
        #         st.error("⚠️ Please enter both name and journal entry before saving.")

# ---------------------------- JOURNAL HISTORY ----------------------------
elif page == "Journal History":
    st.title("📚 Journal History")
    user_name = st.text_input("Enter your name to load your journal entries")

    if user_name:
        journal_entries = load_journal_history(user_name)

        if journal_entries:
            st.markdown(f"### ✍️ Showing {len(journal_entries)} entries for **{user_name}**")
            for entry in reversed(journal_entries):
                with st.expander(f"{entry['date']} • {entry['emotion'].capitalize()}"):
                    st.markdown(f"**Emotion:** {entry['emotion'].capitalize()}")
                    st.markdown(entry['content'])
        else:
            st.info("No journal entries found.")
    else:
        st.info("Please enter your name to view your journal history.")

# ---------------------------- JOURNAL ENTRY ----------------------------
elif page == "Journal Entry":
    import streamlit as st
    import csv
    from datetime import datetime
    import os
    from journal_emotion import detect_journal_emotions

    # Save journal with multiple emotions
    def save_journal(name, emotions, content, filename='journal_entries.csv'):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(filename, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([now, name, ", ".join(emotions), content])
        # st.write(f"✅ Entry saved for {name} at {now}")
        # st.write(f"📄 File saved at: `{os.path.abspath(filename)}`")

    st.title("📝 AI Journal")

    with st.form("journal_form"):
        name = st.text_input("Your Name")
        journal_entry = st.text_area("What's on your mind?")
        submitted = st.form_submit_button("Save Journal Entry")

    if submitted:
        if name and journal_entry:
            emotions, top_emotion = detect_journal_emotions(journal_entry)
            save_journal(name, emotions, journal_entry)
            st.success("✅ Your journal entry has been saved.")
            # st.info(f"📌 Emotions Detected: {', '.join(emotions)}")
        else:
            st.error("⚠️ Please enter both name and journal entry before saving.")

# ---------------------------- PROJECT LOG ----------------------------
elif page == "Project Log":
    import csv
    import os
    import pandas as pd
    import altair as alt
    from datetime import datetime
    from journal_emotion import detect_journal_emotions
    from project_llm_advice import call_llm_advice

    st.title("📘 Project Log & Wellness Dashboard")

    with st.form("project_log_form"):
        name = st.text_input("Your Name")
        project_summary = st.text_area("🧩 What did you work on today?")
        productivity = st.slider("📈 Rate your productivity today (1 - Low, 5 - High)", 1, 10, 5)
        challenges = st.text_area("😓 What challenges did you face today?")
        submitted = st.form_submit_button("Log Entry")

    if submitted:
        if name and (project_summary or challenges):
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            name_clean = name.strip().lower()

            # Detect emotion from challenges
            detected_emotions = detect_journal_emotions(challenges)
            emotion_labels = [e['label'] if isinstance(e, dict) else str(e) for e in detected_emotions]

            # Load mood data
            mood_df = pd.read_json("data/moods.json")
            mood_df['name'] = mood_df['name'].str.lower()
            mood_row = mood_df[mood_df['name'] == name_clean].sort_values('date', ascending=False).head(1)
            mood_score = int(mood_row['mood'].values[0]) if not mood_row.empty else 5
            pressure = int(mood_row['pressure'].values[0]) if not mood_row.empty else 5

            # Load journal entry
            journal_df = pd.read_csv("journal_entries.csv", names=["date", "name", "emotion", "content"])
            journal_df['name'] = journal_df['name'].str.lower()
            journal_row = journal_df[journal_df['name'] == name_clean].sort_values('date', ascending=False).head(1)
            journal_emotion = journal_row['emotion'].values[0] if not journal_row.empty else "neutral"
            journal_text = journal_row['content'].values[0] if not journal_row.empty else ""

            # Get advice
            advice = call_llm_advice(
                name=name,
                task_summary=project_summary,
                productivity=productivity,
                challenges=challenges,
                detected_emotions=emotion_labels,
                pressure=pressure,
                mood=mood_score,
                journal_emotion=journal_emotion,
                journal_text=journal_text
            )

            # Save to logs
            with open('project_logs.csv', 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([now, name, project_summary, productivity, challenges, emotion_labels])

            with open('recommendations.csv', 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([now, name, advice])

            st.success("✅ Project log saved!")
            st.markdown("### 🤖 AI Wellness Recommendation")
            st.info(advice)
        else:
            st.error("⚠️ Please fill in all required fields.")

    # --- Timeline Chart ---
    st.markdown("### 📊 Your Mood & Productivity Timeline")

    try:
        mood_df['date'] = pd.to_datetime(mood_df['date'])
        mood_chart = alt.Chart(mood_df[mood_df['name'] == name.strip().lower()]).transform_fold(
            ['mood', 'pressure']
        ).mark_line(point=True).encode(
            x='date:T',
            y='value:Q',
            color='key:N',
            tooltip=['date:T', 'key:N', 'value:Q']
        ).properties(height=300)

        st.altair_chart(mood_chart, use_container_width=True)
    except Exception as e:
        st.warning(f"📉 Mood chart unavailable: {e}")

    # --- Recommendation History ---
    st.markdown("### 📜 Recommendation History")

    try:
        rec_df = pd.read_csv("recommendations.csv", names=["date", "name", "advice"])
        rec_df['name'] = rec_df['name'].str.lower()
        user_recs = rec_df[rec_df['name'] == name.strip().lower()].sort_values("date", ascending=False)

        for _, row in user_recs.iterrows():
            with st.expander(f"🗓️ {row['date']}"):
                st.markdown(row['advice'])
    except Exception as e:
        st.warning(f"📂 Could not load recommendation history: {e}")
