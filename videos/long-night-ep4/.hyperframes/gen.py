"""The Dimmers · Part 4 — builds compositions/frames from the painted shot system (videos/_tools/dimmers.py)."""
import os, sys
sys.path.insert(0, "/home/user/-/videos/_tools")
from dimmers import build

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print("ok", build(ROOT, 4, "en"))
