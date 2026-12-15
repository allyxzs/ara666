"""CLI do ARA 666 FAQ Automático."""

import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 666 FAQ Automático — perguntas frequentes geradas das conversas reais.

Uso: ara666 <comando> [opções]

Comandos:
  demo                          demonstração offline (conversas fictícias)
  demo --json                   a mesma demo em JSON
  analisar CONVERSAS.json       agrupa perguntas e propõe o FAQ
                                [--limiar 0.5] [--minimo 2] [--json]
  exportar CONVERSAS.json       FAQ proposto em Markdown [--saida FAQ.md]
  grafico [ARQUIVO]             gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]             quadro de cortiça em 127.0.0.1:6660
  --version / --help

CONVERSAS.json: {"conversas": [{"mensagens": [
  {"de": "cliente", "texto": "…"}, {"de": "atendente", "texto": "…"}]}]}
Nada sai da máquina; segredos são mascarados em toda saída.
"""


def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except OSError as erro:
        raise core.ErroFaq(f"não li {core.mascarar_segredos(caminho)}: {erro}")
    except json.JSONDecodeError as erro:
        raise core.ErroFaq(f"{caminho} não é JSON válido: {erro}")


def _imprimir(resultado):
    print(core.relatorio_demo(resultado), end="")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara666 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara666 {comando}")
    try:
        if comando == "demo":
            p.add_argument("--json", action="store_true")
            args = p.parse_args(resto)
            resultado = core.demo()
            if args.json:
                print(json.dumps({"ok": True, "resultado": resultado},
                                 ensure_ascii=False, indent=2))
            else:
                _imprimir(resultado)
        elif comando in ("analisar", "exportar"):
            p.add_argument("arquivo")
            p.add_argument("--limiar", type=float, default=0.5)
            p.add_argument("--minimo", type=int, default=2)
            p.add_argument("--json", action="store_true")
            p.add_argument("--saida")
            args = p.parse_args(resto)
            resultado = core.analisar(_ler_json(args.arquivo),
                                      limiar=args.limiar, minimo=args.minimo)
            if comando == "exportar":
                texto = core.faq_markdown(resultado)
                if args.saida:
                    Path(args.saida).write_text(texto, encoding="utf-8")
                    print(f"FAQ em {args.saida}: "
                          f"{len(resultado['faq_proposto'])} perguntas, "
                          f"{len(resultado['lacunas_sem_resposta'])} lacunas "
                          "comentadas no fim")
                else:
                    print(texto, end="")
            elif args.json:
                print(json.dumps({"ok": True, "resultado": resultado},
                                 ensure_ascii=False, indent=2))
            else:
                _imprimir(resultado)
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            args = p.parse_args(resto)
            destino = Path(args.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=core.PORTA)
            args = p.parse_args(resto)
            servir(args.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except core.ErroFaq as erro:
        print(f"erro: {core.mascarar_segredos(str(erro))}", file=sys.stderr)
        return 1
    return 0
