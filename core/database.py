import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "netpulse.db"


class NetPulseDB:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ping_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    target_key TEXT NOT NULL,
                    target_ip TEXT NOT NULL,
                    latency_ms REAL,
                    jitter_ms REAL,
                    packet_loss REAL NOT NULL,
                    is_up INTEGER NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS speed_tests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    download_mbps REAL NOT NULL,
                    upload_mbps REAL NOT NULL,
                    ping_ms REAL NOT NULL,
                    server_name TEXT DEFAULT '',
                    isp TEXT DEFAULT ''
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_ping_target_time ON ping_logs(target_key, id DESC)")
            conn.commit()

    def add_ping_log(
        self,
        target_key: str,
        target_ip: str,
        latency_ms: Optional[float],
        jitter_ms: Optional[float],
        packet_loss: float,
        is_up: bool,
    ) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._get_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO ping_logs (timestamp, target_key, target_ip, latency_ms, jitter_ms, packet_loss, is_up)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (now, target_key, target_ip, latency_ms, jitter_ms, packet_loss, int(is_up)),
            )
            row_id = cursor.lastrowid
            conn.commit()
        return {
            "id": row_id,
            "timestamp": now,
            "target_key": target_key,
            "target_ip": target_ip,
            "latency_ms": latency_ms,
            "jitter_ms": jitter_ms,
            "packet_loss": packet_loss,
            "is_up": is_up,
        }

    def get_recent_pings(self, target_key: str, limit: int = 40) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            rows = conn.execute(
                """
                SELECT * FROM ping_logs
                WHERE target_key = ?
                ORDER BY id DESC LIMIT ?
                """,
                (target_key, limit),
            ).fetchall()
        result = []
        for r in reversed(rows):
            item = dict(r)
            item["is_up"] = bool(item["is_up"])
            result.append(item)
        return result

    def get_latest_by_target(self) -> Dict[str, Dict[str, Any]]:
        with self._get_conn() as conn:
            rows = conn.execute(
                """
                SELECT p.* FROM ping_logs p
                INNER JOIN (
                    SELECT target_key, MAX(id) AS max_id
                    FROM ping_logs
                    GROUP BY target_key
                ) latest ON p.id = latest.max_id
                """
            ).fetchall()
        summary: Dict[str, Dict[str, Any]] = {}
        for r in rows:
            item = dict(r)
            item["is_up"] = bool(item["is_up"])
            summary[item["target_key"]] = item
        return summary

    def add_speed_test(
        self,
        download_mbps: float,
        upload_mbps: float,
        ping_ms: float,
        server_name: str = "",
        isp: str = "",
    ) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._get_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO speed_tests (timestamp, download_mbps, upload_mbps, ping_ms, server_name, isp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (now, download_mbps, upload_mbps, ping_ms, server_name, isp),
            )
            row_id = cursor.lastrowid
            conn.commit()
        return {
            "id": row_id,
            "timestamp": now,
            "download_mbps": download_mbps,
            "upload_mbps": upload_mbps,
            "ping_ms": ping_ms,
            "server_name": server_name,
            "isp": isp,
        }

    def get_speed_tests(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM speed_tests ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in reversed(rows)]

    def clear_all_logs(self) -> None:
        with self._get_conn() as conn:
            conn.execute("DELETE FROM ping_logs")
            conn.execute("DELETE FROM speed_tests")
            conn.commit()