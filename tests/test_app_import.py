"""Tests for Streamlit entry import path."""

import sys
from pathlib import Path


def test_app_path_setup_makes_src_importable():
    """Replicate path fix from src/app.py when only src/ is on sys.path."""
    root = Path(__file__).resolve().parent.parent
    src_dir = root / "src"
    app_file = src_dir / "app.py"

    saved_path = sys.path.copy()
    try:
        sys.path = [str(src_dir)]
        namespace: dict = {"__file__": str(app_file)}
        exec(
            "import sys\nfrom pathlib import Path\n"
            "_ROOT = Path(__file__).resolve().parent.parent\n"
            "if str(_ROOT) not in sys.path:\n"
            "    sys.path.insert(0, str(_ROOT))\n",
            namespace,
        )
        assert str(root) in sys.path
        import src.config  # noqa: F401
    finally:
        sys.path = saved_path
