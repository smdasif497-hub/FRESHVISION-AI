"""
history_store.py
----------------
Simple local JSON + thumbnail storage for Fresh Vision AI scan history.
Designed to be easy for beginners to inspect and extend.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
from PIL import Image, ImageOps


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
THUMB_DIR = DATA_DIR / "thumbnails"
HISTORY_FILE = DATA_DIR / "history.json"


def _ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)


def load_history() -> List[Dict[str, Any]]:
    """Load saved demo analysis entries from data/history.json (newest first)."""
    _ensure_dirs()
    if not HISTORY_FILE.exists():
        return []
    try:
        content = HISTORY_FILE.read_text(encoding="utf-8")
        data = json.loads(content)
        if isinstance(data, list):
            return data
        return []
    except (json.JSONDecodeError, OSError):
        return []


def _save_history(entries: List[Dict[str, Any]]) -> None:
    _ensure_dirs()
    HISTORY_FILE.write_text(json.dumps(entries, indent=2), encoding="utf-8")


def add_history_entry(
    image: Image.Image,
    filename: str,
    produce_label: str,
    category: str,
    demo_score: int,
    mode_label: str,
    metrics: Dict[str, float],
) -> Dict[str, Any]:
    """Save a thumbnail image and prepend a new demo analysis record."""
    _ensure_dirs()
    entry_id = uuid.uuid4().hex[:10]
    thumb_filename = f"{entry_id}.png"
    thumb_path = THUMB_DIR / thumb_filename

    thumb = ImageOps.exif_transpose(image).convert("RGB")
    thumb.thumbnail((320, 320))
    thumb.save(thumb_path, format="PNG")

    entry = {
        "id": entry_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "filename": filename,
        "produce_label": produce_label,
        "category": category,
        "demo_score": demo_score,
        "is_demo": True,
        "mode_label": mode_label,
        "metrics": metrics,
        "thumbnail_path": str(Path("data") / "thumbnails" / thumb_filename),
    }

    entries = load_history()
    entries.insert(0, entry)
    _save_history(entries)
    return entry


def delete_history_entry(entry_id: str) -> None:
    """Delete a single entry and its thumbnail by ID."""
    entries = load_history()
    remaining = []
    for entry in entries:
        if entry.get("id") == entry_id:
            rel_thumb = entry.get("thumbnail_path")
            if rel_thumb:
                thumb_file = BASE_DIR / rel_thumb
                if thumb_file.exists():
                    try:
                        thumb_file.unlink()
                    except OSError:
                        pass
        else:
            remaining.append(entry)
    _save_history(remaining)


def clear_history() -> None:
    """Remove all saved history records and thumbnail files."""
    _ensure_dirs()
    for thumb in THUMB_DIR.glob("*.png"):
        try:
            thumb.unlink()
        except OSError:
            pass
    _save_history([])
