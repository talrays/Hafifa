import os
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
os.environ["LOG_FILE"] = str(_ROOT / "logs" / "test_api.log")
os.environ["LOG_LEVEL"] = "INFO"
os.environ["DATABASE_URL"] = f"sqlite:///{_ROOT / 'logs' / 'test.db'}"