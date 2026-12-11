"""Repository-local paths and optional dynamics dependency loading."""
import importlib
import os
from pathlib import Path

AUDIT_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = AUDIT_DIR.parent
SOURCE = REPO_DIR / "底经.txt"
EZEKIEL_WORDS = REPO_DIR / "data" / "ezekiel_words.csv"
RESULTS_DIR = AUDIT_DIR / "02_数据"
FIGURES_DIR = AUDIT_DIR / "04_图表"


def load_rk():
    """Load rk_recall_compensation from the environment or RK_RECALL_PATH."""
    try:
        return importlib.import_module("rk_recall_compensation")
    except ModuleNotFoundError as exc:
        configured = os.environ.get("RK_RECALL_PATH")
        if configured and Path(configured).is_dir():
            import sys

            sys.path.insert(0, configured)
            try:
                return importlib.import_module("rk_recall_compensation")
            except ModuleNotFoundError:
                pass
        raise ModuleNotFoundError(
            "The dynamics scripts require rk_recall_compensation. Install the "
            "rk-recall package, or set RK_RECALL_PATH to the directory containing "
            "rk_recall_compensation.py."
        ) from exc
