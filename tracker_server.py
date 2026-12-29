"""Local zero-dependency auto-sync server for Lifetime Growth Tracker.

Serves Quick_Tracker_App.html + PWA assets on http://127.0.0.1:8765
and auto-writes every change straight to:
  - data/daily_log_fact.csv     (Power BI Fact table, exact 13 cols)
  - data/activities_config.csv  (Power BI Dim table, exact 11 cols)
  - data/app_state.json         (Full backup snapshot incl. preferences)
"""
from __future__ import annotations

import csv
import datetime
import io
import json
import mimetypes
import os
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

FACT_CSV = DATA_DIR / "daily_log_fact.csv"
ACT_CSV = DATA_DIR / "activities_config.csv"
STATE_JSON = DATA_DIR / "app_state.json"

HOST = "127.0.0.1"
PORT = int(os.environ.get("TRACKER_PORT", "8765"))

FACT_HEADERS = [
    "LogID", "Date", "ActivityID", "ActivityName", "TargetValue", "Unit",
    "RuleType", "DoneCheck", "ActualValue", "RuleMet", "Score", "Notes", "UpdatedAt",
]
ACT_HEADERS = [
    "ActivityID", "ActivityName", "Category", "Group", "TargetValue", "Unit",
    "RuleType", "Active", "SortOrder", "RuleDescription", "MotivationNote",
]

write_lock = threading.Lock()


def eval_rule_met(act: dict, entry: dict, strict: bool = True) -> bool:
    actual = entry.get("actual", "")
    has_actual = actual not in ("", None)
    if strict and has_actual:
        try:
            v = float(actual)
            t = float(act.get("target", 0))
            rtype = act.get("ruleType", "MIN")
            if rtype == "MIN":
                return v >= t
            if rtype == "MAX":
                return v <= t
            return v >= 1
        except (TypeError, ValueError):
            pass
    return entry.get("done") == "Yes"


def atomic_write_text(path: Path, text: str, utf8_bom: bool = False) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    enc = "utf-8-sig" if utf8_bom else "utf-8"
    with open(tmp, "w", encoding=enc, newline="") as f:
        f.write(text)
    os.replace(tmp, path)


def write_csv_string(headers: list[str], rows: list[list]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(headers)
    w.writerows(rows)
    return buf.getvalue()


def sync_state_to_disk(payload: dict) -> dict:
    activities = payload.get("activities")
    logs = payload.get("logs")
    opts = payload.get("opts") or {}
    if not isinstance(activities, list) or not isinstance(logs, dict):
        raise ValueError("Payload must include 'activities' list and 'logs' dict.")

    strict = bool(opts.get("strict", True))

    # 1. Build activities_config.csv
    act_rows = []
    for idx, a in enumerate(activities, start=1):
        act_rows.append([
            a.get("id", f"ACT{idx:02d}"),
            a.get("name", ""),
            a.get("category", "Growth"),
            a.get("group", "Core"),
            a.get("target", 1),
            a.get("unit", "units"),
            a.get("ruleType", "MIN"),
            "Yes" if a.get("active", True) else "No",
            idx,
            a.get("rule", ""),
            a.get("es", a.get("te", "")),
        ])

    # 2. Build daily_log_fact.csv
    fact_rows = []
    for iso in sorted(logs.keys()):
        day = logs.get(iso) or {}
        entries = day.get("entries") or {}
        notes = day.get("notes", "")
        for a in activities:
            aid = a.get("id")
            e = entries.get(aid)
            if not e:
                continue
            done = e.get("done", "")
            actual = e.get("actual", "")
            if done == "" and actual in ("", None):
                continue
            met = eval_rule_met(a, e, strict=strict)
            fact_rows.append([
                f"{iso}_{aid}",
                iso,
                aid,
                a.get("name", ""),
                a.get("target", 1),
                a.get("unit", "units"),
                a.get("ruleType", "MIN"),
                done or ("Yes" if met else "No"),
                "" if actual is None else actual,
                "Yes" if met else "No",
                1 if met else 0,
                notes,
                e.get("updatedAt") or f"{iso}T21:00:00",
            ])

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    snapshot = {
        "activities": activities,
        "logs": logs,
        "opts": opts,
        "lastSyncedAt": now_iso,
    }

    with write_lock:
        atomic_write_text(ACT_CSV, write_csv_string(ACT_HEADERS, act_rows), utf8_bom=True)
        atomic_write_text(FACT_CSV, write_csv_string(FACT_HEADERS, fact_rows), utf8_bom=True)
        atomic_write_text(STATE_JSON, json.dumps(snapshot, indent=2, ensure_ascii=False), utf8_bom=False)

    return {
        "ok": True,
        "activitiesCount": len(act_rows),
        "factRowsCount": len(fact_rows),
        "lastSyncedAt": now_iso,
    }


def load_state_from_disk() -> dict | None:
    if STATE_JSON.exists():
        try:
            with open(STATE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and data.get("activities"):
                return data
        except (OSError, json.JSONDecodeError):
            pass

    # Fallback: reconstruct from existing CSVs if populated
    logs: dict = {}
    if FACT_CSV.exists():
        try:
            with open(FACT_CSV, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    d = (row.get("Date") or "").strip()
                    aid = (row.get("ActivityID") or "").strip()
                    if not d or not aid:
                        continue
                    day = logs.setdefault(d, {"notes": "", "entries": {}})
                    raw_act = (row.get("ActualValue") or "").strip()
                    val: float | str = ""
                    if raw_act != "":
                        try:
                            num = float(raw_act)
                            val = int(num) if num.is_integer() else num
                        except ValueError:
                            val = raw_act
                    day["entries"][aid] = {
                        "done": (row.get("DoneCheck") or "").strip(),
                        "actual": val,
                        "updatedAt": (row.get("UpdatedAt") or "").strip(),
                    }
                    if row.get("Notes"):
                        day["notes"] = row["Notes"]
        except OSError:
            pass

    if logs:
        return {"activities": None, "logs": logs, "opts": None}
    return None


class TrackerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        # Keep console output quiet & clean
        pass

    def _send_json(self, code: int, obj: dict) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/":
            self.path = "/Quick_Tracker_App.html"
            return super().do_GET()
        if path == "/api/health":
            return self._send_json(HTTPStatus.OK, {
                "ok": True,
                "dataDir": str(DATA_DIR),
                "hasState": STATE_JSON.exists(),
            })
        if path == "/api/state":
            data = load_state_from_disk()
            if data is None:
                return self._send_json(HTTPStatus.OK, {"ok": True, "empty": True})
            return self._send_json(HTTPStatus.OK, {"ok": True, "empty": False, "state": data})
        return super().do_GET()

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path != "/api/sync":
            return self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Unknown endpoint"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8")
            payload = json.loads(body)
            result = sync_state_to_disk(payload)
            return self._send_json(HTTPStatus.OK, result)
        except Exception as exc:
            return self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})


def main() -> None:
    mimetypes.add_type("application/manifest+json", ".json")
    open_browser = "--no-browser" not in sys.argv
    url = f"http://{HOST}:{PORT}/Quick_Tracker_App.html"

    server = ThreadingHTTPServer((HOST, PORT), TrackerHandler)
    print(f"Lifetime Growth Tracker running at {url}")
    print(f"Auto-syncing live to: {DATA_DIR}")
    print("Keep this window open while tracking. Press Ctrl+C to stop.")

    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
