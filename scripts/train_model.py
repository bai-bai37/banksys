#!/usr/bin/env python3
"""Offline training entrypoint."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("SKLEARN_ENABLE_THREADPOOLCTL", "0")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.model.train import train_and_save  # noqa: E402


def main() -> int:
    metrics = train_and_save()
    print("Training complete.")
    print(f"  accuracy: {metrics['accuracy']:.4f}")
    print(f"  f1_yes:   {metrics['f1_yes']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
