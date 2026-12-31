import os
import re
import secrets

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

ROLE_ENV = {
    "employee": "EMPLOYEE_API_KEY",  # submit prompts
    "service": "SERVICE_API_KEY",    # store facts and assessments
    "security": "SECURITY_API_KEY",  # read facts and alerts
}


def require(*allowed_roles: str):
    """Dependency that lets only the listed roles through."""

    def check(key: str | None = Security(api_key_header)) -> str:
        if key:
            for role, env_name in ROLE_ENV.items():
                expected = os.getenv(env_name)
                if expected and secrets.compare_digest(key.encode(), expected.encode()):
                    if role in allowed_roles:
                        return role
                    raise HTTPException(403, "Not allowed for this role")
        raise HTTPException(401, "Missing or invalid API key")

    return check


SECRET_PATTERNS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
    "API secret key": r"\bsk-[A-Za-z0-9_-]{20,}",
    "JWT token": r"\beyJ[\w-]+\.[\w-]+\.[\w-]+",
    "password or token": r"(?i)(password|passwd|pwd|api[_-]?key|secret|token)\s*[:=]\s*(?![\[<*])\S{4,}",
    "URL with password": r"\w+://[^/\s:]+:(?![\[<*])[^@\s/]+@",
}


def find_secrets(prompt: str) -> list[str]:
    """Return the types of secrets found, never the secret values."""
    return [name for name, pattern in SECRET_PATTERNS.items() if re.search(pattern, prompt)]