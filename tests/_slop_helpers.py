import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "slop"
sys.path.insert(0, str(ROOT / "scripts"))

IDS = [
    "purple-gradient", "three-feature-cards", "tiny-uppercase-eyebrow", "pulsing-icon", "glowing-text",
    "emoji-lucide-spam", "fake-dashboard-hero", "wall-of-text", "fictional-names",
]
