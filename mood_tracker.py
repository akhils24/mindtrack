import json
from datetime import datetime
import os
import pandas as pd

DATA_FILE = "data/moods.json"

# Ensure file exists
def init_storage():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)

def save_mood(name, mood_score, pressure):
    init_storage()
    with open(DATA_FILE, "r") as f:
        data = json.load(f)

    data.append({
        "name": name,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "mood": mood_score,
        "pressure": pressure,
        'mood_label': pressure  # <-- New
    })

    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def load_mood_history():
    init_storage()
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
    return pd.DataFrame(data)
