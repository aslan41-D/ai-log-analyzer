import re
import subprocess
from typing import Generator, List, Dict

# Log tipine göre regex kalıpları
PATTERNS = {
    "ssh": {
        "Failed Password": r"Failed password",
        "Invalid User": r"Invalid user",
        "Authentication Failure": r"authentication failure",
        "Sudo Command": r"sudo:.*COMMAND",
        "Root Login": r"Accepted password for root",
    },
    "web": {
        "SQL Injection": r"UNION.*SELECT|OR 1=1|'--|sqlmap",
        "Directory Scan": r"/\.env|/\.git|wp-admin|admin\.php|\.bak",
        "XSS": r"<script>|alert\(",
        "Path Traversal": r"\.\./",
        "404 Flood": r" 404 ",
    },
    "database": {
        "Failed Login": r"Login failed|Access denied",
        "Suspicious Query": r"INTO OUTFILE|LOAD_FILE|UNION SELECT|DROP TABLE|TRUNCATE",
        "Privilege Escalation": r"GRANT ALL|CREATE USER|ALTER USER|SET GLOBAL",
        "Suspicious Access": r"@'%'|from 192\.168\.|from 10\.",
    },
}

def extract_suspicious_events_from_file(file_path: str, log_type: str) -> List[Dict]:
    """Dosyayı okur, şüpheli satırları döndürür."""
    patterns = PATTERNS.get(log_type, PATTERNS["ssh"])
    events = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                for event_type, pattern in patterns.items():
                    if re.search(pattern, line, re.IGNORECASE):
                        events.append({"type": event_type, "log": line.strip()})
                        break
    except FileNotFoundError:
        return [{"type": "ERROR", "log": f"Dosya bulunamadı: {file_path}"}]
    except PermissionError:
        return [{"type": "ERROR", "log": f"Okuma izni yok: {file_path} (sudo deneyin)"}]
    return events

def tail_f(file_path: str) -> Generator[str, None, None]:
    """`tail -f` benzeri canlı log takibi (eğitim amaçlı; arayüz dosya pozisyonu takip eder)."""
    proc = subprocess.Popen(
        ["tail", "-f", "-n", "0", file_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    try:
        for line in iter(proc.stdout.readline, ""):
            yield line.strip()
    finally:
        proc.terminate()
        proc.wait()

def filter_live_line(line: str, log_type: str) -> Dict | None:
    """Canlı gelen tek bir satırı filtreler. Eşleşme varsa sözlük döndürür."""
    patterns = PATTERNS.get(log_type, PATTERNS["ssh"])
    for event_type, pattern in patterns.items():
        if re.search(pattern, line, re.IGNORECASE):
            return {"type": event_type, "log": line.strip()}
    return None
