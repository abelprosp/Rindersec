from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit


CONTACT_FIELDS = {"nome": 100, "email": 254, "empresa": 120, "telefone": 30, "mensagem": 2000}


def save_contact(database, contact):
    database.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with sqlite3.connect(database) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS contatos (
                id INTEGER PRIMARY KEY,
                recebido_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                nome TEXT NOT NULL,
                email TEXT NOT NULL,
                empresa TEXT NOT NULL,
                telefone TEXT NOT NULL,
                mensagem TEXT NOT NULL
            )
        """)
        connection.execute("""
            INSERT INTO contatos (nome, email, empresa, telefone, mensagem)
            VALUES (:nome, :email, :empresa, :telefone, :mensagem)
        """, contact)


class SiteHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, contacts_db, **kwargs):
        self.contacts_db = contacts_db
        super().__init__(*args, **kwargs)

    def do_POST(self):
        if urlsplit(self.path).path != "/contato-comercial":
            self.send_error(404)
            return
        if self.headers.get("Sec-Fetch-Site") == "cross-site":
            self.send_contact_result(403, "Envie a solicitação pelo formulário da RINder.")
            return
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            self.send_contact_result(415, "Formato de formulário inválido.")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 32_768:
                raise ValueError
            data = parse_qs(self.rfile.read(length).decode("utf-8"), max_num_fields=len(CONTACT_FIELDS))
            contact = {field: data.get(field, [""])[0].strip() for field in CONTACT_FIELDS}
            if any(len(value) > CONTACT_FIELDS[field] for field, value in contact.items()):
                raise ValueError
            if not contact["nome"] or not contact["mensagem"] or not re.fullmatch(r"[^\s@]+@[^\s@]+", contact["email"]):
                raise ValueError
        except (ValueError, UnicodeError):
            self.send_contact_result(400, "Preencha nome, e-mail válido e mensagem.")
            return

        try:
            save_contact(self.contacts_db, contact)
        except (OSError, sqlite3.Error) as error:
            self.log_error("Falha ao gravar contato comercial: %s", error)
            self.send_contact_result(503, "Não foi possível enviar agora. Tente novamente.")
            return
        self.send_contact_result(201, "Solicitação registrada com sucesso.")

    def send_contact_result(self, status, message):
        as_json = "application/json" in self.headers.get("Accept", "")
        content_type = "application/json" if as_json else "text/plain"
        body = (json.dumps({"message": message}) if as_json else message).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_head(self):
        # As rotas publicadas pelo Framer podem vir sem a barra final.
        path = Path(self.translate_path(self.path))
        if path.suffix == ".framercms" and path.is_file():
            query = parse_qs(urlsplit(self.path).query)
            if "range" in query:
                return self.send_cms_ranges(path, query["range"][0])
        if path.is_dir() and (path / "index.html").is_file():
            self.path = "/" + (path / "index.html").relative_to(self.directory).as_posix()
        return super().send_head()

    def send_cms_ranges(self, path, ranges):
        # O Framer espera os intervalos concatenados em uma resposta 200.
        size = path.stat().st_size
        try:
            spans = [tuple(map(int, span.split("-"))) for span in ranges.split(",")]
            if any(not 0 <= start <= end < size for start, end in spans):
                raise ValueError
        except ValueError:
            self.send_error(416, "Invalid CMS range")
            return None

        body = BytesIO()
        with path.open("rb") as source:
            for start, end in spans:
                source.seek(start)
                body.write(source.read(end - start + 1))
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(body.tell()))
        self.end_headers()
        body.seek(0)
        return body


if __name__ == "__main__":
    parser = ArgumentParser(description="Abre uma prévia local do site.")
    parser.add_argument("--porta", type=int, default=8765)
    parser.add_argument("--listar-contatos", action="store_true", help="Lista as solicitações comerciais salvas.")
    options = parser.parse_args()
    port = options.porta
    directory = Path(__file__).resolve().parent
    contacts_db = Path.home() / ".local" / "share" / "rinder-security" / "contatos.sqlite3"
    if options.listar_contatos:
        contacts = []
        if contacts_db.is_file():
            with sqlite3.connect(f"{contacts_db.as_uri()}?mode=ro", uri=True) as connection:
                connection.row_factory = sqlite3.Row
                contacts = [dict(row) for row in connection.execute("SELECT * FROM contatos ORDER BY id DESC")]
        print(json.dumps(contacts, ensure_ascii=False, indent=2))
        raise SystemExit
    handler = partial(SiteHandler, directory=str(directory), contacts_db=contacts_db)
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Abra http://127.0.0.1:{port}", flush=True)
        server.serve_forever()
