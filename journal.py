import streamlit as st
import csv
from datetime import datetime
import os

# Map emotion to journaling prompt
def get_journal_prompt(emotion):
    prompts = {
        "joy": "What made you feel happy today?",
        "sadness": "What’s weighing on your mind?",
        "anger": "What triggered these feelings?",
        "fear": "Is there something you're worried about?",
        "surprise": "What unexpected thing happened recently?",
        "disgust": "What is bothering you deeply today?",
        "neutral": "Describe your thoughts today."
    }
    return prompts.get(emotion.lower(), "How are you feeling today?")

# Save journal entry

def save_journal(name, emotion, content, filename='journal_entries.csv'):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("Writing to:", os.path.abspath(filename))  # Add this line
    with open(filename, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([now, name, emotion, content])


def load_journal_history(name, filename='journal_entries.csv'):
    entries = []
    try:
        with open(filename, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) == 4:
                    date, entry_name, emotion, content = row
                    if name is None or entry_name == name:
                        entries.append({
                            'date': date,
                            'name': entry_name,
                            'emotion': emotion,
                            'content': content
                        })
    except FileNotFoundError:
        pass  # Return empty if file doesn't exist
    return sorted(entries, key=lambda x: x['date'], reverse=True)

from transformers import pipeline

# Load model once
journal_emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    return_all_scores=False  # Only top emotion
)

def detect_journal_emotion(text):
    """
    Detects the dominant emotion in a journal entry using a transformer model.
    Returns the emotion label in lowercase (e.g., 'sadness', 'joy').
    """
    if not text.strip():
        return "neutral"

    try:
        result = journal_emotion_model(text)
        top_emotion = result[0]['label'].lower()
        return top_emotion
    except Exception as e:
        print(f"Emotion detection failed: {e}")
        return "neutral"
