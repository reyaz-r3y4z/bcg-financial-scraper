from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def list_pdf_files() -> list[Path]:
    """Return all PDF files in the raw-data directory."""
    return sorted(RAW_DATA_DIR.glob("*.pdf"))