from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

ENV_FILE_NAME = ".env"

LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
LOG_RECORD_FORMAT = "{asctime} {levelname} [{name}] {message}"
LOG_RECORD_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"
LOG_FILE_ENCODING = "utf-8"
