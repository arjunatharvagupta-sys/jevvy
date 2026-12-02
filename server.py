#!/usr/bin/env python3
"""
Jev Answers — local helper.

Serves the friendly web UI on http://localhost:8710 and forwards its requests
to the TypeSafe System One API using your key (kept out of the browser).

Run:  python3 server.py
"""
import json
import os
import sys
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8710
API_URL = "https://api.typesafe.ai/v1/systemone"

# --- TypeSafe API key ------------------------------------------------------
# Your key is embedded here; you can also override it with the
# TYPESAFE_API_KEY environment variable.
API_KEY = os.environ.get(
    "TYPESAFE_API_KEY",
    "apikey_2174522aececf4914eb28c999e0af3ad0288_dcacc64da4ca07026dafb14522dbcc5e913a538bf548d6220f6ea007de08e587",
)
# ----------------------------------------------------------------------------

ROOT = os.path.dirname(os.path.abspath(__file__))

# Friendly text for the failure modes a user can actually cause.
FRIENDLY_ERRORS = {
    401: "Your API key was not accepted. Check TYPESAFE_API_KEY in server.py.",
    402: "Your TypeSafe account is out of credits.",
    403: "This API key is not allowed to use Jev. Check your TypeSafe dashboard.",
    413: "Your text is too long for Jev to read in one go. Try shortening it.",
    429: "Too many requests right now. Wait a few seconds and try again.",
    500: "TypeSafe had a problem on their end. Please try again.",
    502: "TypeSafe had a problem on their end. Please try again.",
    503: "Jev is briefly unavailable. Please try again in a moment.",
    524: "The request took too long. Try shortening your text and run it again.",
    529: "Jev is busy right now. Please try again shortly.",
}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            try:
                with open(os.path.join(ROOT, "index.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            except FileNotFoundError:
                return self._send(404, {"error": "index.html not found next to server.py"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/ask":
            return self._send(404, {"error": "not found"})

        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"friendly": "That request was malformed. Please reload the page."})

        if not API_KEY or "PASTE-YOUR" in API_KEY:
            return self._send(500, {"friendly": "No API key configured. Add your TypeSafe key to server.py (API_KEY) and restart."})

        body = json.dumps(payload).encode()
        req = urllib.request.Request(
            API_URL,
            data=body,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                try:
                    return self._send(resp.status, json.loads(data))
                except json.JSONDecodeError:
                    return self._send(resp.status, data, "application/json")
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                err_body = json.loads(e.read() or b"{}")
                detail = err_body.get("error", {}).get("message", "") or str(err_body)
            except Exception:
                pass
            friendly = FRIENDLY_ERRORS.get(e.code, f"Something went wrong (error {e.code}). Please try again.")
            return self._send(e.code, {"friendly": friendly, "detail": detail})
        except urllib.error.URLError as e:
            return self._send(502, {"friendly": "Couldn't reach TypeSafe from your computer. Check your internet connection.", "detail": str(e.reason)})
        except TimeoutError:
            return self._send(524, {"friendly": "The request took too long. Try shortening your text."})

    def log_message(self, fmt, *args):
        try:
            sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))
        except Exception:
            pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    try:
        print(f"  Jev Answers is running:  http://localhost:{PORT}")
        print("  Keep this window open. Stop with Ctrl+C.")
    except Exception:
        pass  # output stream may be closed when run detached
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")


if __name__ == "__main__":
    main()
