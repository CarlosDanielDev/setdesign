import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "dna" / "reference.css"
sys.path.insert(0, str(ROOT / "scripts"))

COMPLETE = {
    "reference": "fixture",
    "font": {"families": ["Inter"]},
    "type_scale": [13, 16, 28, 40],
    "spacing": [8, 16, 24],
    "radius": [8, 12],
    "contrast": {"pairs": [{"fg": "#111111", "bg": "#ffffff", "ratio": 18.88}], "min_ratio": 18.88},
    "transition_ms": [150, 200, 300],
    "approved_by": "Owner Name",
}
