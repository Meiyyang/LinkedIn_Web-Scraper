from __future__ import annotations

import json
import os
from typing import Set

STATE_FILE = os.path.join(os.path.dirname(__file__), "state.json")


def load_sent_ids() -> Set[str]:
    if not os.path.exists(STATE_FILE):
        return set()
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return set(data.get("sent_ids", []))
    except Exception:
        return set()


def save_sent_ids(sent_ids: Set[str]) -> None:
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"sent_ids": sorted(list(sent_ids))}, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
