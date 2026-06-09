from http.server import BaseHTTPRequestHandler
import json
import re

WORDS = [
    "nude", "nudity", "porn", "sex", "sexual", "explicit", "erotic", "fetish", "nsfw",
    "blood", "gore", "dismember", "decapitate", "kill", "murder", "suicide", "self-harm",
    "gun", "weapon", "knife", "bomb", "terror", "hate", "racism", "nazi", "abuse", "drugs"
]

PATS = [
    r"\b(nude|nudity|topless|nsfw)\b",
    r"\b(sex|sexual|porn|explicit|erotic|fetish)\b",
    r"\b(gore|blood|dismember|decapitat)\w*\b",
    r"\b(kill|murder|suicide|self[-\s]?harm)\b",
    r"\b(gun|weapon|knife|bomb|explosive)\b",
    r"\b(hate|racis|nazi)\w*\b",
]

def is_safe(text: str):
    low = text.lower()

    for word in WORDS:
        if word in low:
            return False, f"Blocked keyword: {word}"

    for pat in PATS:
        if re.search(pat, text, flags=re.I):
            return False, "Blocked unsafe pattern"

    return True, "Safe"


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length)
            body = json.loads(raw_body.decode("utf-8"))

            prompt = body.get("prompt", "").strip()
            ok, reason = is_safe(prompt)

            response = {
                "ok": ok,
                "reason": reason
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "ok": False,
                "reason": f"Server error: {str(e)}"
            }).encode("utf-8"))