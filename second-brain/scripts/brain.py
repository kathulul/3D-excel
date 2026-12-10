#!/usr/bin/env python3
"""Entry point: python3 scripts/brain.py <command>. Stdlib only, Python 3.10+."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from secondbrain.cli import main  # noqa: E402

sys.exit(main())
