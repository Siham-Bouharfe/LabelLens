"""Small standard-library web server for the LabelLens prototype."""
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from database import ROOT, initialize, search

HOST = "127.0.0.1"
PORT = 8000


class LabelLensHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/beauty/"):
            self.get_beauty_product(self.path.rsplit("/", 1)[-1].split("?", 1)[0])
            return
        relative = "index.html" if self.path in ("/", "/index.html") else self.path.lstrip("/").split("?", 1)[0]
        requested = (ROOT / relative).resolve()
        if ROOT not in requested.parents or not requested.is_file():
            self.send_error(404)
            return
        body = requested.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(requested.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/search":
            self.send_error(404)
            return
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 100_000)
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            category = str(payload.get("category", "cosmétique"))
            text = str(payload.get("text", ""))[:2000]
        except (ValueError, UnicodeDecodeError, AttributeError):
            self.send_json(400, {"error": "Requête invalide"})
            return
        matches = search(category, text)
        self.send_json(200, {"matches": matches, "category": category,
                             "note": "Référentiel de démarrage ; une correspondance ne constitue pas une évaluation de sécurité."})

    def get_beauty_product(self, barcode):
        if not barcode.isdigit() or not 8 <= len(barcode) <= 14:
            self.send_json(400, {"error": "Code-barres invalide. Saisissez entre 8 et 14 chiffres."})
            return
        url = f"https://world.openbeautyfacts.org/api/v2/product/{barcode}.json?fields=code,product_name,brands,ingredients_text,ingredients_text_fr"
        request = Request(url, headers={"User-Agent": "LabelLens/0.1 (educational prototype)"})
        try:
            with urlopen(request, timeout=8) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if payload.get("status") != 1:
                self.send_json(404, {"error": "Produit absent de la base Open Beauty Facts.", "products": []})
                return
            product = payload.get("product", {})
            self.send_json(200, {"products": [{
                "name": product.get("product_name", "Produit sans nom"),
                "brands": product.get("brands", ""),
                "ingredients": product.get("ingredients_text_fr") or product.get("ingredients_text", "Composition non renseignée"),
                "source_url": f"https://world.openbeautyfacts.org/product/{barcode}"
            }], "source": "Open Beauty Facts", "note": "Données contributives, susceptibles d’être incomplètes. Aucune conclusion de sécurité n’est déduite."})
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, OSError):
            self.send_json(502, {"error": "Open Beauty Facts est momentanément inaccessible.", "products": []})


if __name__ == "__main__":
    initialize()
    print(f"LabelLens disponible sur http://{HOST}:{PORT}")
    ThreadingHTTPServer((HOST, PORT), LabelLensHandler).serve_forever()
