import json
import numpy as np
from pathlib import Path

DATA_PATH = Path(__file__).parent.parent / "data" / "attractions.json"

WALK_SPEED = 2.0  # 格/min
DAY_FACTORS = {
    "weekday": 0.7,
    "weekend": 1.0,
    "holiday": 1.5,
}

TIME_SLOTS = {
    "morning": (0, 120),
    "noon": (120, 240),
    "afternoon": (240, 360),
    "evening": (360, 510),
}

def time_slot_factor(minute_of_day):
    if minute_of_day < 120:
        return 1.3
    elif minute_of_day < 240:
        return 1.0
    elif minute_of_day < 360:
        return 0.85
    elif minute_of_day < 480:
        return 1.1
    else:
        return 0.8


class Park:
    def __init__(self, data_path=None):
        path = Path(data_path) if data_path else DATA_PATH
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.attractions = raw
        self.n = len(raw)
        self.coords = np.array([[a["x"], a["y"]] for a in raw])
        self._precompute_distances()

    def _precompute_distances(self):
        diff = self.coords[:, None, :] - self.coords[None, :, :]
        self.dist_matrix = np.sqrt((diff ** 2).sum(axis=2))
        self.time_matrix = self.dist_matrix / WALK_SPEED

    def queue_time(self, attr_id, minute_of_day, day_type):
        base_q = self.attractions[attr_id]["popularity"] * 10
        day_factor = DAY_FACTORS.get(day_type, 1.0)
        tsf = time_slot_factor(minute_of_day)
        return int(base_q * day_factor * tsf)

    def get_attraction(self, attr_id):
        return self.attractions[attr_id]

    def timed_shows(self):
        return [a for a in self.attractions if a["timed_show"]]

    def normal_attractions(self):
        return [a for a in self.attractions if not a["timed_show"]]

    def park_open(self):
        return 510
