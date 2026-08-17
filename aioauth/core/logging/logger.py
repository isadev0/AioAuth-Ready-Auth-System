import logging
import sys
from typing import Any, Dict


class SensitiveDataFilter(logging.Filter):
    """Filter out sensitive credentials from log outputs."""
    SENSITIVE_KEYS = {"password", "password_hash", "token", "secret", "authorization", "mfa_secret", "refresh_token"}

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, dict):
            record.msg = self._sanitize_dict(record.msg)
        elif isinstance(record.msg, str):
            for key in self.SENSITIVE_KEYS:
                if key in record.msg.lower() and "=" in record.msg:
                    record.msg = f"[SENSITIVE_LOG_MASKED: {key}]"
        return True

    def _sanitize_dict(self, d: Dict[str, Any]) -> Dict[str, Any]:
        sanitized = {}
        for k, v in d.items():
            if k.lower() in self.SENSITIVE_KEYS:
                sanitized[k] = "***MASKED***"
            elif isinstance(v, dict):
                sanitized[k] = self._sanitize_dict(v)
            else:
                sanitized[k] = v
        return sanitized


def get_logger(name: str = "aioauth") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] [%(name)s] [req_id=%(request_id)s]: %(message)s',
            defaults={"request_id": "system"}
        )
        handler.setFormatter(formatter)
        handler.addFilter(SensitiveDataFilter())
        logger.addHandler(handler)
    return logger


logger = get_logger()
