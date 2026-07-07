import json
import math
import random
from pathlib import Path

from src.settings import HIGH_SCORE_FILE


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def random_direction(speed):
    angle = random.uniform(-0.55, 0.55)
    return [math.cos(angle) * speed, math.sin(angle) * speed]


def save_high_score(score):
    try:
        HIGH_SCORE_FILE.write_text(json.dumps({"score": score}, indent=2), encoding="utf-8")
    except OSError:
        return


def load_high_score():
    try:
        if not HIGH_SCORE_FILE.exists():
            return 0
        data = json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
        return int(data.get("score", 0))
    except (OSError, json.JSONDecodeError):
        return 0
