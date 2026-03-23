from pathlib import Path

# Define paths relative to this file's directory using pathlib (Modern Standard)
CURRENT_DIR = Path(__file__).parent
MUNICIPALITIES_SEED_PATH = CURRENT_DIR / "sources" / "municipalities_seed.json"

MUNICIPALITIES_SEED = ["Waterloo"]
