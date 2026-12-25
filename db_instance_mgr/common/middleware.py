import logging
import time

logger = logging.getLogger("request_timing")


class RequestTimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.perf_counter()
        try:
            response = self.get_response(request)
        except Exception:
            cost_ms = (time.perf_counter() - start) * 1000
            logger.exception(
                "%s %s failed %.2fms",
                request.method,
                request.path,
                cost_ms,
            )
            raise

        cost_ms = (time.perf_counter() - start) * 1000
        response["X-Response-Time-ms"] = f"{cost_ms:.2f}"
        logger.info("%s %s %.2fms", request.method, request.path, cost_ms)
        return response
