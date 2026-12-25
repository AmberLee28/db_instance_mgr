import socket
import time


def probe_tcp(host: str, port: int, timeout: float = 3.0) -> dict:
    start = time.perf_counter()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            latency_ms = (time.perf_counter() - start) * 1000
            return {
                "reachable": True,
                "latency_ms": round(latency_ms, 2),
                "reason": "",
            }
    except socket.timeout:
        return {"reachable": False, "latency_ms": None, "reason": "timeout"}
    except socket.gaierror:
        return {"reachable": False, "latency_ms": None, "reason": "dns_failed"}
    except OSError as exc:
        return {
            "reachable": False,
            "latency_ms": None,
            "reason": "connect_failed",
            "detail": str(exc),
        }
