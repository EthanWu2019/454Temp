from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional, Tuple


@dataclass(frozen=True)
class Report:
    """A stable, explicit representation for a human-readable report."""
    timestamp: datetime
    lines: tuple[str, ...]

    def to_text(self) -> str:
        header = self.timestamp.isoformat(timespec="seconds")
        body = "\n".join(self.lines)
        return header + "\n\n" + body + "\n"


def _coerce_to_lines(workout_summary: Any) -> Iterable[str]:
    # If it's a mapping, write each key-value on one line
    if isinstance(workout_summary, Mapping):
        for k, v in workout_summary.items():
            yield f"{k}: {v}"
        return

    # If it's already a list/tuple of lines, use it
    if isinstance(workout_summary, (list, tuple)):
        for item in workout_summary:
            yield str(item)
        return

    # Fallback
    yield str(workout_summary)


def write_report(workout_summary: Any, output_path: str) -> Tuple[bool, Optional[str]]:
    """Writes a human-readable report (text) to output_path.

    Returns: (ok, error_message)
    """
    try:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        report = Report(timestamp=datetime.now(), lines=tuple(_coerce_to_lines(workout_summary)))
        path.write_text(report.to_text(), encoding="utf-8")
        return True, None
    except OSError as e:
        return False, f"I/O error writing report: {e}"
    except Exception as e:
        return False, str(e)


def send_email_report(
    email_address: str,
    report_path: str,
    outbox_dir: str = "outbox",
) -> Tuple[bool, Optional[str]]:
    """Mock email sender: logs sending actions to outbox/sent_emails.log

    Returns: (ok, error_message)
    """
    try:
        report = Path(report_path)
        if not report.exists():
            return False, f"Report not found: {report_path}"

        outbox = Path(outbox_dir)
        outbox.mkdir(parents=True, exist_ok=True)

        log = outbox / "sent_emails.log"
        ts = datetime.now().isoformat(timespec="seconds")
        size = report.stat().st_size

        # Keep log format consistent and machine-parseable
        line = f"{ts} | to={email_address} | path={report.resolve()} | size_bytes={size}\n"
        with log.open("a", encoding="utf-8") as f:
            f.write(line)

        return True, None
    except OSError as e:
        return False, f"I/O error writing email log: {e}"
    except Exception as e:
        return False, str(e)