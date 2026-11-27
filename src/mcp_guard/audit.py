import json
from datetime import datetime, timezone


def append_record(log_path, record):
    line = {"schema_version": 1, "ts": datetime.now(timezone.utc).isoformat(), **record}
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


def ensure_log_writable(log_path):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8"):
        pass
