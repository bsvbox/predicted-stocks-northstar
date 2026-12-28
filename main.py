"""Northstar Equity Desk sandbox entrypoint (authored for predicted-stocks-week-01).

Strategy: long-only SPY/QQQ/AAPL/MSFT/NVDA momentum, 15% gross cap,
5% per symbol, -0.30% drawdown stop, +0.50% profit lock, mf1 tagging.
Sandbox entrypoint for predicted-stocks-week-01 (program/v1, Python 3.13, stdlib only).

Copies PREDICTED.json from the repository root (/bot) to /output/PREDICTED.json.
Live trading runs on your own infrastructure using starter/python/main.py or starter/node/bot.mjs;
this sandbox runs with no network and env_secrets: false.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys

STRATEGY = {"symbols": ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"], "gross_cap": 0.15, "per_symbol_cap": 0.05, "drawdown_stop": -0.003, "profit_lock": 0.005}


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
