import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "blocks"
sys.path.insert(0, str(ROOT / "scripts"))

GOOD_BLOCK = {"source": "beui.dev", "version": "1.4.2", "file": "components/x.tsx"}
