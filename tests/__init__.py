"""Test package. Importing it makes the scripts/ folder importable (``import retheme``)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
