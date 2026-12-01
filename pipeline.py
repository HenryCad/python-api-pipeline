import logging, sys, time
from dataclasses import dataclass, field
from pathlib import Path

import panda as pd
import requests

logging.basicConfig(level=logging.Info, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("pipeline")

class FauxApiHandler(BaseHTTPRequestHandler):
    items: list[dict] = []
    lock = threading.Lock()

    def do_POST(self):
        if self.path.rstrip("/") != "/items":
            self._repondre(404, {"erreur": "endpoint inconnu"})
            return
        longueur = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(longueur))
        if payload.get("amount", 0) > 1_000_000:
            self._repondre(422, {"erreur": "montant trop élevé"})
            return
        with FauxApiHandler.lock:
            payload["api_id"] = 1000 + len(FauxApiHandler.items)
            FauxApiHandler.items.append(payload)
        self._repondre(201, {"ok": True, "api_id": payload["api_id"]})

    def do_GET(self):
        if self.path.rstrip("/") == "/items":
            self._repondre(200, {"total": len(FauxApiHandler.items), "items": FauxApiHandler.items})
        else:
            self._repondre(404, {"erreur": "endpoint inconnu"})

    def _repondre(self, code: int, corps: dict):
        data = json.dumps(corps).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass

def demarrer_serveur(port: int = 8765) -> ThreadingHTTPServer:
    serveur = ThreadingHTTPServer(("127.0.0.1", port), FauxApiHandler)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    print(f"🧪 Faux serveur API démarré sur http://127.0.0.1:{port}")
    return serveur
