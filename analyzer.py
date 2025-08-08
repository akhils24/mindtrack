from transformers import pipeline
import numpy as np

# Load model once
emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    return_all_scores=True
)

def analyze_feelings(text):
    # Get list of all emotion scores
    all_emotions = emotion_model(text)[0]

    # Filter emotions with confidence > 0.5
    strong_emotions = [e for e in all_emotions if e['score'] > 0.5]

    if strong_emotions:
        # Format each emotion into a readable line
        output_lines = [
            f"{e['label']}: {e['score']:.2f}" for e in strong_emotions
        ]
        return "Detected Strong Emotions:\n" + "\n".join(output_lines)
    else:
        return "No dominant emotion detected (confidence < 0.5)"

