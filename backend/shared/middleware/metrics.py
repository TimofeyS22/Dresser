from __future__ import annotations

import threading
import time

from fastapi import Request
from fastapi.responses import Response
try:
    from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

    _PROM_AVAILABLE = True
except Exception:  # pragma: no cover - runtime environment dependent
    _PROM_AVAILABLE = False
    CONTENT_TYPE_LATEST = "text/plain; version=0.0.4; charset=utf-8"

    _fallback_lock = threading.Lock()
    _fallback_requests_total: dict[tuple[str, str, str], float] = {}
    _fallback_latency_sum: dict[tuple[str, str], float] = {}
    _fallback_latency_count: dict[tuple[str, str], float] = {}

    class _FallbackCounterMetric:
        def __init__(self, labels: dict[str, str]):
            self._labels = labels

        def inc(self, amount: float = 1.0):
            method = self._labels.get("method", "unknown")
            path = self._labels.get("path", "unknown")
            status_code = self._labels.get("status_code", "unknown")
            key = (method, path, status_code)
            with _fallback_lock:
                _fallback_requests_total[key] = _fallback_requests_total.get(key, 0.0) + amount

    class _FallbackHistogramMetric:
        def __init__(self, labels: dict[str, str]):
            self._labels = labels

        def observe(self, value: float):
            method = self._labels.get("method", "unknown")
            path = self._labels.get("path", "unknown")
            key = (method, path)
            with _fallback_lock:
                _fallback_latency_sum[key] = _fallback_latency_sum.get(key, 0.0) + float(value)
                _fallback_latency_count[key] = _fallback_latency_count.get(key, 0.0) + 1.0

    class _FallbackCounter:
        def labels(self, **kwargs):
            return _FallbackCounterMetric(kwargs)

    class _FallbackHistogram:
        def labels(self, **kwargs):
            return _FallbackHistogramMetric(kwargs)

    def Counter(*args, **kwargs):  # type: ignore[no-redef]
        return _FallbackCounter()

    def Histogram(*args, **kwargs):  # type: ignore[no-redef]
        return _FallbackHistogram()

    def _fmt_labels(labels: dict[str, str]) -> str:
        if not labels:
            return ""
        parts = []
        for k, v in labels.items():
            safe = str(v).replace("\\", "\\\\").replace('"', '\\"')
            parts.append(f'{k}="{safe}"')
        return "{" + ",".join(parts) + "}"

    def generate_latest() -> bytes:  # type: ignore[no-redef]
        lines: list[str] = [
            "# HELP dresser_http_requests_total Total number of HTTP requests",
            "# TYPE dresser_http_requests_total counter",
        ]
        with _fallback_lock:
            for (method, path, status_code), value in sorted(_fallback_requests_total.items()):
                labels = _fmt_labels({"method": method, "path": path, "status_code": status_code})
                lines.append(f"dresser_http_requests_total{labels} {value}")

            lines.extend(
                [
                    "# HELP dresser_http_request_duration_seconds HTTP request latency in seconds",
                    "# TYPE dresser_http_request_duration_seconds summary",
                ]
            )
            keys = sorted(set(_fallback_latency_sum.keys()) | set(_fallback_latency_count.keys()))
            for method, path in keys:
                labels = _fmt_labels({"method": method, "path": path})
                sum_value = _fallback_latency_sum.get((method, path), 0.0)
                count_value = _fallback_latency_count.get((method, path), 0.0)
                lines.append(f"dresser_http_request_duration_seconds_sum{labels} {sum_value}")
                lines.append(f"dresser_http_request_duration_seconds_count{labels} {count_value}")

        lines.extend(
            [
                "# HELP dresser_metrics_exporter_ready 1 if Prometheus exporter is available",
                "# TYPE dresser_metrics_exporter_ready gauge",
                "dresser_metrics_exporter_ready 0",
            ]
        )
        return ("\n".join(lines) + "\n").encode("utf-8")


REQUEST_COUNT = Counter(
    "dresser_http_requests_total",
    "Total number of HTTP requests",
    ["method", "path", "status_code"],
)

REQUEST_LATENCY_SECONDS = Histogram(
    "dresser_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)


def _template_path(path: str) -> str:
    import re

    # Replace UUIDs with {id}
    path = re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "{id}", path)
    # Replace numeric IDs with {id}
    path = re.sub(r"/\d+(?=/|$)", "/{id}", path)
    return path


async def metrics_middleware(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - started

    method = request.method
    path = _template_path(request.url.path)
    status_code = str(response.status_code)

    REQUEST_COUNT.labels(method=method, path=path, status_code=status_code).inc()
    REQUEST_LATENCY_SECONDS.labels(method=method, path=path).observe(elapsed)
    return response


async def prometheus_metrics() -> Response:
    payload = generate_latest()
    return Response(content=payload, media_type=CONTENT_TYPE_LATEST)
