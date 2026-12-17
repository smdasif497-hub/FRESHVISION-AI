"""
demo_analyzer.py
----------------
Beginner-friendly DEMO analysis module for Fresh Vision AI.

IMPORTANT:
This file does NOT run a trained AI/ML model.
It computes simple RGB color statistics with Pillow as a transparent
placeholder heuristic so the frontend dashboard, results section, and
history workflow can be demonstrated and tested honestly.
"""

from dataclasses import dataclass
from typing import Dict, Optional
from PIL import Image, ImageOps


CATEGORIES = ("Fresh", "Moderately Fresh", "Spoiled")


@dataclass
class DemoAnalysisResult:
    """Structured output returned by the demo analyzer."""

    category: str
    demo_score: int
    produce_label: str
    is_demo: bool
    mode_label: str
    explanation: str
    recommendation: str
    metrics: Dict[str, float]


CATEGORY_META = {
    "Fresh": {
        "badge_bg": "#E8F5E9",
        "badge_border": "#66BB6A",
        "badge_text": "#1B5E20",
        "accent": "#2E7D32",
        "recommendation": (
            "Sample tip (Demo): Appears crisp and vibrant in this placeholder check. "
            "Store in a cool, dry, or refrigerated spot depending on produce type."
        ),
    },
    "Moderately Fresh": {
        "badge_bg": "#FFF8E1",
        "badge_border": "#FFB300",
        "badge_text": "#8D4E00",
        "accent": "#EF6C00",
        "recommendation": (
            "Sample tip (Demo): Best used soon. Inspect for soft spots before eating "
            "or consider cooking, blending, or refrigerating promptly."
        ),
    },
    "Spoiled": {
        "badge_bg": "#FFEBEE",
        "badge_border": "#EF5350",
        "badge_text": "#8E0000",
        "accent": "#C62828",
        "recommendation": (
            "Sample tip (Demo): Significant dull or dark tones detected in this demo check. "
            "Inspect carefully for mold, odor, or rot and compost/discard if spoiled."
        ),
    },
}


def compute_image_color_stats(image: Image.Image) -> Dict[str, float]:
    """
    Measure simple, real pixel statistics from an uploaded image using Pillow.
    These are basic color measurements (not AI predictions).
    """
    rgb_image = ImageOps.exif_transpose(image).convert("RGB")
    sample = rgb_image.resize((96, 96))
    if hasattr(sample, "get_flattened_data"):
        pixels = list(sample.get_flattened_data())
    else:
        pixels = list(sample.getdata())
    total = len(pixels) or 1

    brightness_sum = 0.0
    vivid_count = 0
    dark_or_dull_count = 0

    for r, g, b in pixels:
        brightness = (r + g + b) / 3.0
        brightness_sum += brightness

        channel_spread = max(r, g, b) - min(r, g, b)
        # Vivid pixels tend to have strong color separation and moderate-to-high brightness
        if channel_spread >= 45 and brightness >= 75:
            vivid_count += 1

        # Very dark or muddy brownish/grayish pixels
        if brightness < 65 or (r > g > b and brightness < 120 and channel_spread < 55):
            dark_or_dull_count += 1

    avg_brightness = round((brightness_sum / total) / 255.0 * 100.0, 1)
    vivid_ratio = round((vivid_count / total) * 100.0, 1)
    dark_ratio = round((dark_or_dull_count / total) * 100.0, 1)

    return {
        "avg_brightness_pct": avg_brightness,
        "vivid_color_pct": vivid_ratio,
        "dark_dull_pct": dark_ratio,
    }


def run_demo_analysis(
    image: Image.Image,
    produce_label: str = "Unspecified Produce",
    forced_category: Optional[str] = None,
) -> DemoAnalysisResult:
    """
    Run a clearly labelled DEMO analysis on an uploaded fruit/vegetable image.

    If `forced_category` is provided (one of Fresh, Moderately Fresh, Spoiled),
    it lets the user preview that UI state during a presentation.
    Otherwise, it uses a simple color-based placeholder rule.
    """
    stats = compute_image_color_stats(image)

    if forced_category in CATEGORIES:
        category = forced_category
        score_map = {"Fresh": 90, "Moderately Fresh": 62, "Spoiled": 24}
        demo_score = score_map[category]
        mode_label = "DEMO PREVIEW (Manual Category Selected — Not AI)"
        explanation = (
            f"Manual UI preview selected for '{category}'. "
            "No machine learning inference was performed."
        )
    else:
        # Simple transparent placeholder score derived from vividness vs. dark/dull pixels
        raw_score = (
            50.0
            + (stats["vivid_color_pct"] * 0.55)
            + (stats["avg_brightness_pct"] * 0.15)
            - (stats["dark_dull_pct"] * 0.85)
        )
        demo_score = max(5, min(98, int(round(raw_score))))

        if demo_score >= 70:
            category = "Fresh"
        elif demo_score >= 45:
            category = "Moderately Fresh"
        else:
            category = "Spoiled"

        mode_label = "DEMO HEURISTIC (Color-Based Placeholder — Not AI)"
        explanation = (
            "Calculated using a simple Pillow RGB color heuristic "
            "(brightness, vivid color ratio, and dark/dull pixel ratio). "
            "Replace this function later with your trained ML/CNN model."
        )

    return DemoAnalysisResult(
        category=category,
        demo_score=demo_score,
        produce_label=produce_label.strip() or "Unspecified Produce",
        is_demo=True,
        mode_label=mode_label,
        explanation=explanation,
        recommendation=CATEGORY_META[category]["recommendation"],
        metrics=stats,
    )
