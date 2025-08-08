from transformers import pipeline

# Load emotion model
journal_emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    return_all_scores=True
)



def detect_journal_emotions(text, threshold=0.5):
    """
    Detect multiple emotions with score > threshold.
    Returns: (list of emotions, top_emotion)
    """
    if not text.strip():
        return ["neutral"], "neutral"

    results = journal_emotion_model(text)[0]
    strong_emotions = [res for res in results if res['score'] > threshold]

    if not strong_emotions:
        return ["neutral"], "neutral"

    emotion_labels = [e['label'].lower() for e in strong_emotions]
    top_emotion = max(strong_emotions, key=lambda x: x['score'])['label'].lower()

    return emotion_labels, top_emotion
