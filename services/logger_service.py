from datetime import datetime
from pathlib import Path
from threading import Lock

class LoggerService:
    def __init__(self, file_path: str = None):
        self._lock = Lock()
        self._log_file = Path(file_path or Path(__file__).resolve().parents[1] / "data/log.txt")
        self._log_file.parent.mkdir(parents=True, exist_ok=True)
        if not self._log_file.exists():
            self._log_file.touch()

    def log(self, message: str, level: str = "INFO"):
        ts = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
        line = f"{ts} — {level} — {message}\n"
        with self._lock:
            with self._log_file.open("a", encoding="utf-8") as f:
                f.write(line)

    def read_log(self, lines: int = 200) -> str:
        with self._lock:
            data = self._log_file.read_text(encoding="utf-8")
        all_lines = data.splitlines()
        return "\n".join(all_lines[-lines:]) if lines else data