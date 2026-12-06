import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional
import speedtest


def detect_default_gateway() -> str:
    creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform.startswith("win") else 0
    try:
        if sys.platform.startswith("win"):
            proc = subprocess.run(
                ["ipconfig"], capture_output=True, text=True, timeout=5, creationflags=creation_flags
            )
            matches = re.findall(r"Default Gateway[.\s]*:\s*(\d+\.\d+\.\d+\.\d+)", proc.stdout)
            for gw in matches:
                if gw != "0.0.0.0":
                    return gw
        else:
            proc = subprocess.run(["ip", "route"], capture_output=True, text=True, timeout=5)
            match = re.search(r"default via (\d+\.\d+\.\d+\.\d+)", proc.stdout)
            if match:
                return match.group(1)
    except Exception:
        pass
    return "192.168.1.1"


def get_default_targets() -> List[Dict[str, str]]:
    gateway_ip = detect_default_gateway()
    return [
        {"key": "gateway", "ip": gateway_ip},
        {"key": "cloudflare", "ip": "1.1.1.1"},
        {"key": "google", "ip": "8.8.8.8"},
    ]


def measure_ping_and_jitter(ip: str, count: int = 4) -> Dict[str, Any]:
    flag = "-n" if sys.platform.startswith("win") else "-c"
    cmd = ["ping", flag, str(count), "-w", "1000", ip]
    creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform.startswith("win") else 0

    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=10, creationflags=creation_flags
        )
        output = proc.stdout

        times = [float(t) for t in re.findall(r"time[=<]\s*(\d+(?:\.\d+)?)\s*ms", output, re.IGNORECASE)]

        if not times:
            return {
                "is_up": False,
                "latency_ms": None,
                "jitter_ms": None,
                "packet_loss": 100.0,
            }

        packet_loss = round(max(0.0, ((count - len(times)) / count) * 100.0), 1)
        avg_latency = round(sum(times) / len(times), 2)

        if len(times) > 1:
            diffs = [abs(times[i] - times[i - 1]) for i in range(1, len(times))]
            jitter = round(sum(diffs) / len(diffs), 2)
        else:
            jitter = 0.0

        return {
            "is_up": True,
            "latency_ms": avg_latency,
            "jitter_ms": jitter,
            "packet_loss": packet_loss,
        }
    except Exception:
        return {
            "is_up": False,
            "latency_ms": None,
            "jitter_ms": None,
            "packet_loss": 100.0,
        }


def probe_all_targets(targets: Optional[List[Dict[str, str]]] = None) -> List[Dict[str, Any]]:
    target_list = targets or get_default_targets()
    results: List[Dict[str, Any]] = []

    def _worker(target: Dict[str, str]) -> Dict[str, Any]:
        metrics = measure_ping_and_jitter(target["ip"], count=4)
        return {
            "key": target["key"],
            "ip": target["ip"],
            **metrics,
        }

    with ThreadPoolExecutor(max_workers=len(target_list)) as executor:
        futures = [executor.submit(_worker, t) for t in target_list]
        for f in futures:
            results.append(f.result())

    return results


def run_internet_speedtest() -> Dict[str, Any]:
    st = speedtest.Speedtest(secure=True)
    st.get_best_server()
    download_bps = st.download()
    upload_bps = st.upload(pre_allocate=False)
    res = st.results.dict()

    server_info = res.get("server", {})
    client_info = res.get("client", {})
    server_label = f"{server_info.get('sponsor', '')} ({server_info.get('name', '')})".strip(" ()")

    return {
        "download_mbps": round(download_bps / 1_000_000, 2),
        "upload_mbps": round(upload_bps / 1_000_000, 2),
        "ping_ms": round(float(res.get("ping", 0.0)), 1),
        "server_name": server_label or "Auto Server",
        "isp": client_info.get("isp", "Unknown ISP"),
    }