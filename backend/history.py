
import os
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HISTORY_FILE = os.path.join(BASE_DIR, "scan_history.json")


def save_scan_history(filename, vulnerabilities, summary):

    history = get_scan_history()

    record = {
        "filename": filename,
        "date": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "total_vulnerabilities": len(vulnerabilities),
        "summary": summary,
        "vulnerabilities": vulnerabilities
    }

    history.insert(0, record)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def get_scan_history():

    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []
