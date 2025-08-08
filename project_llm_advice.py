import requests
from itertools import chain
import os
from journal_emotion import detect_journal_emotions

# ========== CONFIG ==========

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {GROQ_API_KEY}"
}

# ========== MAIN FUNCTION ==========
def call_llm_advice(name, task_summary, productivity, challenges, detected_emotions,
                    pressure, mood, journal_emotion, journal_text):
    
    # Flatten emotion labels if needed
    emotion_labels = list(chain.from_iterable(
        [e['label']] if isinstance(e, dict) else ([e] if isinstance(e, str) else e)
        for e in detected_emotions
    ))

    prompt = f"""
    You are a helpful wellness assistant for gig workers.

    Here is today's user summary:
    - Name: {name}
    - Project Task: {task_summary}
    - Challenges Faced: {challenges}
    - Detected Emotions (from challenge): {', '.join(emotion_labels)}
    - Productivity Score: {productivity} / 10
    - Mood Score: {mood} / 10 (higher = more stressed)
    - Pressure Level: {pressure} / 10
    - Latest Journal Emotion: {journal_emotion}
    - Journal Notes: {journal_text}

    Based on this data, provide personalized advice to help {name} manage their stress and emotional state while staying productive. Make it empathetic, supportive, and suggest 2–3 practical tips.
    """

    try:
        response = requests.post(
            GROQ_ENDPOINT,
            headers=HEADERS,
            json={
                "model": GROQ_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            }
        )

        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            return f"❌ Error from Groq API [{response.status_code}]: {response.text}"

    except Exception as e:
        return f"❌ Exception while calling Groq: {str(e)}"
