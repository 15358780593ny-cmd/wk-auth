import json
import os
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

KEYS = json.loads(os.environ.get("WK_KEYS", "{}"))

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        key = qs.get("key", [""])[0]
        hwid = qs.get("hwid", [""])[0]
        if not key or not hwid:
            result = {"valid": False, "reason": "missing_params"}
        else:
            data = KEYS.get(key)
            if not data:
                result = {"valid": False, "reason": "invalid_key"}
            elif data.get("banned"):
                result = {"valid": False, "reason": "banned"}
            elif data.get("hwid") and data["hwid"] != hwid:
                result = {"valid": False, "reason": "hwid_mismatch"}
            else:
                result = {"valid": True, "plan": data.get("plan", "standard")}
        body = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)
