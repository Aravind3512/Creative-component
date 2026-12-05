"""Operator credential boundary, deliberately excluded from the public runtime."""

import base64
import json
import re


def operator_headers(url: str, key: str) -> dict[str, str]:
    if not re.fullmatch(r"https://[a-z0-9]{10,40}\.supabase\.co", url):
        raise ValueError("Expected a canonical Supabase project URL")
    headers = {"apikey": key, "Accept-Encoding": "gzip, deflate, identity"}
    if key.startswith("sb_secret_"):
        return headers
    if key.count(".") == 2:
        try:
            encoded = key.split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
        except (ValueError, UnicodeError) as error:
            raise ValueError("Invalid operator API key") from error
        if isinstance(claims, dict) and claims.get("role") == "service_role":
            headers["Authorization"] = "Bearer " + key
            return headers
    raise PermissionError("Operation requires an operator service credential")
