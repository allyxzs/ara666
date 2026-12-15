"""Servidor HTTP local do ARA 666 — só 127.0.0.1:6660, sem rede externa."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import pagina_html


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            caminho = self.path.split("?")[0]
            if caminho == "/":
                self._enviar(200, pagina_html(), "text/html; charset=utf-8")
            elif caminho == "/api/health":
                self._enviar(200, json.dumps(
                    {"ok": True, "agente": "ara666",
                     "nome": "FAQ Automático", "versao": core.VERSAO,
                     "porta": core.PORTA}, ensure_ascii=False))
            elif caminho == "/api/demo":
                self._enviar(200, json.dumps(
                    {"ok": True, "resultado": core.demo()},
                    ensure_ascii=False))
            else:
                self._enviar(404, json.dumps(
                    {"ok": False, "erro": "rota não encontrada"},
                    ensure_ascii=False))

        def do_POST(self):
            if self.path.split("?")[0] != "/api/analisar":
                self._enviar(404, json.dumps(
                    {"ok": False, "erro": "rota não encontrada"},
                    ensure_ascii=False))
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                if tamanho > 1024 * 1024:
                    raise core.ErroFaq("corpo da requisição grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if not isinstance(corpo, dict):
                    raise core.ErroFaq("corpo precisa ser um objeto JSON")
                limiar = float(corpo.pop("limiar", 0.5))
                minimo = int(corpo.pop("minimo", 2))
                resultado = core.analisar(corpo, limiar=limiar, minimo=minimo)
                self._enviar(200, json.dumps(
                    {"ok": True, "resultado": resultado}, ensure_ascii=False))
            except (ValueError, core.ErroFaq) as erro:
                self._enviar(400, json.dumps(
                    {"ok": False, "erro": str(erro)}, ensure_ascii=False))

    return Handler


def servir(porta=core.PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 666 FAQ Automático em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
