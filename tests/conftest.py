import sys
from pathlib import Path

# Paket kurulmadan da (pip install -e . olmadan) testler çalışsın.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
