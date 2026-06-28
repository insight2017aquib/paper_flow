import re
from pathlib import Path

def sanitize_filename(name):
    """Remove invalid characters for filenames and truncate."""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    return re.sub(r'\s+', ' ', name).strip()[:120]

def is_valid_pdf(filepath: Path):
    """Check if a file is a valid PDF."""
    try:
        if filepath.stat().st_size < 20 * 1024:  # Less than 20KB is suspicious
            return False
        with open(filepath, "rb") as f:
            header = f.read(4)
            return header == b"%PDF"
    except Exception:
        return False
