import pandas as pd
import json
from datetime import datetime
from journal_emotion import detect_journal_emotions

# Load data
mood_df = pd.read_json("data/moods.json")
journal_df = pd.read_csv("journal_entries.csv")
project_df = pd.read_csv("project_logs.csv")
# journal_df = pd.read_csv("journal_entries.csv", header=None, names=["date", "name", "emotion", "content"])


# Normalize name format
def normalize_name(name):
    return name.strip().lower()

user = "akhil"
user = normalize_name(user)

# print("Project Log Columns:", project_df.columns.tolist())

# 1. Get the latest project log
latest_log = project_df[project_df['name'].str.lower() == user].sort_values('date', ascending=False).iloc[0]
challenges_text = latest_log['challenges']
productivity = latest_log['productivity']
log_date = latest_log['date']

# 2. Detect emotion from challenge description
detected_emotions = detect_journal_emotions(challenges_text)

# 3. Get latest mood data
mood_df['name'] = mood_df['name'].str.lower()
latest_mood = mood_df[mood_df['name'] == user].sort_values('date', ascending=False).iloc[0]
mood_score = latest_mood['mood']
pressure = latest_mood['pressure']

# 4. Get latest journal entry
journal_df['name'] = journal_df['name'].str.lower()
latest_journal = journal_df[journal_df['name'] == user].sort_values('date', ascending=False).iloc[0]
journal_emotion = latest_journal['emotion']
journal_text = latest_journal['content']

# 5. Generate advice (basic logic for now — can be replaced with LLM later)
def generate_advice(emotion_list, mood, productivity):
    emotions = [e['label'] if isinstance(e, dict) else e for e in emotion_list]
    if 'sadness' in emotions or mood >= 8:
        return "You're under high emotional strain. Consider taking a break or asking for support."
    elif 'anger' in emotions:
        return "Try to pinpoint frustrations and take short mental breaks. Deep breaths help!"
    elif productivity < 5:
        return "Boost focus with small, achievable goals. Celebrate tiny wins!"
    else:
        return "Keep up the good work! You're managing well. Maintain the balance."

# Run logic
advice = generate_advice(detected_emotions, pressure, productivity)

# Output
print(f"\n📅 Project Log Date: {log_date}")
print(f"📝 Challenges: {challenges_text}")
print(f"📊 Productivity: {productivity}")
print(f"🎯 Detected Emotions: {detected_emotions}")
print(f"📈 Mood Score: {mood_score} | Pressure: {pressure}")
print(f"📔 Latest Journal Emotion: {journal_emotion}")
print(f"🧠 Advice: {advice}")
