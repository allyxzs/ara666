import json
import subprocess
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from faq_automatico import core  # noqa: E402
from faq_automatico.server import fazer_handler  # noqa: E402
from faq_automatico.web import pagina_html  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_normalizar_e_radical(self):
        self.assertEqual(core.normalizar("Horário, ÇÃÕ!"), "horario cao")
        self.assertEqual(core.radical("entregam"), core.radical("entrega"))
        self.assertEqual(core.radical("trocar"), core.radical("troca"))

    def test_palavras_chave_sem_vazias(self):
        chaves = core.palavras_chave("Qual o horário de funcionamento?")
        self.assertEqual(chaves, {"horari", "funcion"})

    def test_similaridade_sobreposicao(self):
        self.assertEqual(core.similaridade({"a", "b"}, {"a", "b", "c"}), 1.0)
        self.assertEqual(core.similaridade({"a"}, {"b"}), 0.0)
        self.assertEqual(core.similaridade(set(), {"b"}), 0.0)

    def test_demo_agrupa_e_propoe_faq(self):
        r = core.demo()
        self.assertEqual(r["total_perguntas"], 14)
        self.assertEqual(len(r["faq_proposto"]), 4)
        self.assertEqual(r["faq_proposto"][0]["frequencia"], 3)
        self.assertIn("8h às 18h", r["faq_proposto"][0]["resposta_sugerida"])
        self.assertEqual(r["cobertura_faq"], 0.71)

    def test_lacunas_sem_resposta(self):
        r = core.demo()
        perguntas = [c["pergunta"] for c in r["lacunas_sem_resposta"]]
        self.assertTrue(any("outro estado" in p for p in perguntas))
        self.assertTrue(all(c["resposta_sugerida"] is None
                            for c in r["lacunas_sem_resposta"]))

    def test_resposta_mais_usada_vence(self):
        conversas = {"conversas": [
            {"pergunta": "Aceitam pix?", "resposta": "Sim, pix na hora."},
            {"pergunta": "Vocês aceitam pix?", "resposta": "Sim, pix na hora."},
            {"pergunta": "Aceitam pagamento por pix?",
             "resposta": "Pix e cartão."},
        ]}
        r = core.analisar(conversas)
        self.assertEqual(len(r["faq_proposto"]), 1)
        cartao = r["faq_proposto"][0]
        self.assertEqual(cartao["resposta_sugerida"], "Sim, pix na hora.")
        self.assertEqual(cartao["vezes_resposta_mais_usada"], 2)

    def test_minimo_filtra_cartao_raro_mas_nao_lacuna(self):
        r = core.analisar({"conversas": core.DEMO_CONVERSAS}, minimo=3)
        self.assertTrue(all(c["frequencia"] >= 3 for c in r["faq_proposto"]))
        self.assertEqual(len(r["faq_proposto"]), 2)

    def test_pares_cliente_atendente_e_pendente(self):
        pares = core.validar_conversas({"conversas": [
            {"mensagens": [
                {"de": "cliente", "texto": "Primeira?"},
                {"de": "cliente", "texto": "Segunda?"},
                {"de": "atendente", "texto": "Resposta."},
                {"de": "cliente", "texto": "Terceira sem resposta?"},
            ]},
        ]})
        self.assertEqual(pares, [("Primeira?", None),
                                 ("Segunda?", "Resposta."),
                                 ("Terceira sem resposta?", None)])

    def test_entradas_invalidas(self):
        with self.assertRaises(core.ErroFaq):
            core.analisar({"conversas": []})
        with self.assertRaises(core.ErroFaq):
            core.analisar({"conversas": [{"mensagens": [
                {"de": "robô", "texto": "oi"}]}]})
        with self.assertRaises(core.ErroFaq):
            core.analisar({"conversas": core.DEMO_CONVERSAS}, limiar=2)

    def test_segredos_mascarados(self):
        r = core.demo()
        texto = json.dumps(r, ensure_ascii=False)
        self.assertNotIn("marina@exemplo.com", texto)
        self.assertIn("•••@•••", texto)
        self.assertEqual(core.mascarar_segredos("token=abc"), "token=••••")

    def test_demo_deterministica_e_grafico(self):
        self.assertEqual(core.demo(), core.demo())
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertTrue(svg.startswith("<svg "))
        self.assertIn("lacuna", svg)

    def test_exportar_markdown(self):
        md = core.faq_markdown(core.demo())
        self.assertIn("# Perguntas frequentes", md)
        self.assertIn("## Qual o horário de funcionamento?", md)
        self.assertIn("Lacunas sem resposta (não publicar)", md)


class TestServidorEPagina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["agente"], "ara666")
        self.assertEqual(dados["porta"], 6660)

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(len(json.loads(corpo)["resultado"]["faq_proposto"]), 4)
        _, html = self._get("/")
        self.assertIn("quadro de cortiça", html)
        self.assertIn("percevejo", html)
        self.assertIn("SEM RESPOSTA", html)

    def test_post_analisar(self):
        corpo = json.dumps({"conversas": core.DEMO_CONVERSAS}).encode()
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=corpo,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido) as r:
            dados = json.loads(r.read().decode("utf-8"))
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["resultado"]["total_perguntas"], 14)

    def test_pagina_html_direta(self):
        self.assertIn("ARA 666 · FAQ Automático", pagina_html())


class TestCli(unittest.TestCase):
    def _rodar(self, *args):
        return subprocess.run([str(RAIZ / "bin" / "ara666"), *args],
                              capture_output=True, text=True, cwd=RAIZ)

    def test_version_e_demo(self):
        self.assertIn("ara666 1.0.0", self._rodar("--version").stdout)
        demo = self._rodar("demo")
        self.assertEqual(demo.returncode, 0)
        self.assertIn("FAQ proposto", demo.stdout)

    def test_analisar_exemplo(self):
        r = self._rodar("analisar", "exemplo/conversas.json")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Lacunas sem resposta", r.stdout)

    def test_exportar_exemplo(self):
        r = self._rodar("exportar", "exemplo/conversas.json")
        self.assertEqual(r.returncode, 0)
        self.assertIn("# Perguntas frequentes", r.stdout)

    def test_comando_desconhecido(self):
        self.assertEqual(self._rodar("voar").returncode, 2)


if __name__ == "__main__":
    unittest.main()
