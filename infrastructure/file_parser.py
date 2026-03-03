import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime, timezone

@dataclass(frozen=True)
class RunnerRecord:
    first_name: str
    last_name: str
    nfc_tag_id: Optional[str]
    rfid_tag_id: Optional[str]
    email: str

    @property
    def name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def to_dict(self) -> Dict[str, str]:
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "name": self.name,
            "nfc_tag_id": self.nfc_tag_id or "",
            "rfid_tag_id": self.rfid_tag_id or "",
            "email": self.email
        }

_FIRST_NAME_KEYS = ("first name", "first_name", "firstname", "name")
_LAST_NAME_KEYS = ("last name", "last_name", "lastname")
_NFC_KEYS = ("nfc tag", "nfc_tag_id", "nfc_tag")
_RFID_KEYS = ("rfid tag", "rfid_tag_id", "rfid")
_EMAIL_KEYS = ("email address", "email")

def _normalize_row(row: Dict[str, Optional[str]]) -> Dict[str, str]:
    return {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}

def _first_present(norm: Dict[str, str], keys: tuple[str, ...]) -> Optional[str]:
    for k in keys:
        if norm.get(k): return norm.get(k)
    return None

def parse_runner_records_from_csv(file_path: str) -> List[RunnerRecord]:
    path = Path(file_path)
    if not path.exists(): return []

    runners: List[RunnerRecord] = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            norm = _normalize_row(row)
            first_name = _first_present(norm, _FIRST_NAME_KEYS) or "Unknown"
            last_name = _first_present(norm, _LAST_NAME_KEYS) or ""
            nfc = _first_present(norm, _NFC_KEYS)
            rfid = _first_present(norm, _RFID_KEYS)
            email = _first_present(norm, _EMAIL_KEYS) or ""

            runners.append(RunnerRecord(
                first_name=first_name,
                last_name=last_name,
                nfc_tag_id=(nfc if nfc else None),
                rfid_tag_id=(rfid if rfid else None),
                email=email
            ))
    return runners

def parse_runners_from_csv(file_path: str) -> List[Dict[str, str]]:
    try:
        return [r.to_dict() for r in parse_runner_records_from_csv(file_path)]
    except Exception as e:
        print(f"CSV Parsing error: {e}")
        return []

def parse_events_csv(file_path: str) -> List[List[str]]:
    """Parses simulation events from CSV, returning raw tokens per line."""
    path = Path(file_path)
    if not path.exists(): return []
    
    events = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            cleaned = [col.strip() for col in row if col.strip()]
            if cleaned: events.append(cleaned)
    return events

def epoch_ms_to_datetime(ms_str: str) -> datetime:
    """Converts a millisecond epoch string to a UTC datetime."""
    ms = int(ms_str)
    return datetime.fromtimestamp(ms / 1000.0, timezone.utc)