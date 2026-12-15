"""Núcleo do ARA 666 FAQ Automático.

Perguntas frequentes geradas das conversas reais — sem sair da
máquina e sem IA: cada pergunta do cliente é normalizada (sem
acentos, sem palavras vazias, radical simples por sufixo) e agrupada
por similaridade (coeficiente de sobreposição) entre conjuntos
de palavras. Cada grupo
vira um cartão de FAQ proposto: pergunta representativa (a forma mais
comum), frequência, resposta mais usada pelos atendentes e exemplos.
Grupo sem nenhuma resposta vira lacuna — a lista do que a equipe
ainda precisa responder. Segredos são mascarados em toda saída.
"""

import json
import re
import unicodedata
from collections import Counter

VERSAO = "1.0.0"
PORTA = 6660
DATA_REFERENCIA = "2026-12-15"

PALAVRAS_VAZIAS = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do", "da",
    "dos", "das", "em", "no", "na", "nos", "nas", "por", "para", "pra",
    "com", "sem", "que", "qual", "quais", "como", "onde", "quando",
    "quem", "eu", "voce", "voces", "me", "meu", "minha", "se", "e",
    "ou", "ao", "aos", "ser", "esta", "estao", "tem", "ter", "foi",
    "sao", "era", "ja", "mais", "muito", "favor", "porfavor", "ola",
    "oi", "bom", "dia", "boa", "tarde", "noite", "obrigado", "obrigada",
    "quero", "queria", "gostaria", "saber", "pode", "podem", "consigo",
    "quanto", "quantos", "quanta", "quantas",
}

# Sufixos cortados para aproximar flexões (entrega/entregar/entregam).
SUFIXOS = ("amentos", "amento", "idades", "idade", "adores", "adora",
           "ador", "acoes", "acao", "mente", "ando", "endo", "indo",
           "aram", "eram", "iram", "amos", "emos", "imos", "aria",
           "eria", "iria", "ava", "eva", "iva", "ado", "ada", "ados",
           "adas", "ido", "ida", "idos", "idas", "ar", "er", "ir",
           "am", "em", "im", "ou", "eu", "iu", "ei", "ai", "as", "os",
           "es", "a", "o", "e", "s")


class ErroFaq(Exception):
    pass


def normalizar(texto):
    """Minúsculas, sem acentos, só letras/números/espaço."""
    sem_acento = unicodedata.normalize("NFD", str(texto))
    sem_acento = "".join(c for c in sem_acento
                         if unicodedata.category(c) != "Mn")
    limpo = re.sub(r"[^a-z0-9]+", " ", sem_acento.lower())
    return re.sub(r"\s+", " ", limpo).strip()


def radical(palavra):
    """Radical simples: corta o sufixo mais longo que sobra ≥3 letras."""
    for sufixo in SUFIXOS:
        if palavra.endswith(sufixo) and len(palavra) - len(sufixo) >= 3:
            return palavra[: -len(sufixo)]
    return palavra


def palavras_chave(texto):
    """Conjunto de radicais úteis da pergunta (sem palavras vazias)."""
    return {radical(p) for p in normalizar(texto).split()
            if p not in PALAVRAS_VAZIAS and len(p) >= 3}


def similaridade(a, b):
    """Coeficiente de sobreposição |a∩b| / min(|a|,|b|) (0..1).

    Perguntas reais variam muito de tamanho ("horário?" × "qual o
    horário de funcionamento no sábado?"); a sobreposição mede quanto
    da pergunta menor está contida na maior, sem punir o tamanho.
    """
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def mascarar_segredos(texto):
    texto = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "•••@•••", str(texto))
    texto = re.sub(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "•••.•••.•••-••", texto)
    texto = re.sub(r"\b(?:\d[ -]?){13,19}\b", "•••• •••• •••• ••••", texto)
    texto = re.sub(r"(\(?\d{2}\)?\s?)?9?\d{4}[- ]\d{4}\b", "••••-••••", texto)
    texto = re.sub(r"(token|senha|chave)\s*[:=]\s*\S+", r"\1=••••",
                   texto, flags=re.IGNORECASE)
    return texto


def validar_conversas(bruto):
    """Aceita lista de conversas ou {'conversas': [...]}.

    Cada conversa: {'id': ..., 'mensagens': [{'de': 'cliente'|'atendente',
    'texto': ...}]}. Também aceita atalho {'pergunta': ..., 'resposta': ...}.
    Retorna lista de pares (pergunta, resposta|None) na ordem dada:
    cada mensagem de cliente pareia com a próxima do atendente.
    """
    if isinstance(bruto, dict):
        bruto = bruto.get("conversas")
    if not isinstance(bruto, list) or not bruto:
        raise ErroFaq("esperado {'conversas': [...]} ou lista de conversas")
    pares = []
    for i, conversa in enumerate(bruto):
        if not isinstance(conversa, dict):
            raise ErroFaq(f"conversa {i} inválida")
        if "pergunta" in conversa:
            pergunta = str(conversa.get("pergunta", "")).strip()
            resposta = conversa.get("resposta")
            if not pergunta:
                raise ErroFaq(f"conversa {i} sem pergunta")
            pares.append((pergunta,
                          str(resposta).strip() if resposta else None))
            continue
        mensagens = conversa.get("mensagens")
        if not isinstance(mensagens, list):
            raise ErroFaq(f"conversa {i} sem 'mensagens' nem 'pergunta'")
        pendente = None
        for mensagem in mensagens:
            if not isinstance(mensagem, dict):
                raise ErroFaq(f"mensagem inválida na conversa {i}")
            de = str(mensagem.get("de", "")).strip().lower()
            texto = str(mensagem.get("texto", "")).strip()
            if not texto:
                continue
            if de == "cliente":
                if pendente is not None:
                    pares.append((pendente, None))
                pendente = texto
            elif de in ("atendente", "humano", "equipe"):
                if pendente is not None:
                    pares.append((pendente, texto))
                    pendente = None
            else:
                raise ErroFaq(f"remetente desconhecido: {de!r} "
                              "(use cliente/atendente)")
        if pendente is not None:
            pares.append((pendente, None))
    if not pares:
        raise ErroFaq("nenhuma pergunta de cliente encontrada")
    return pares


def agrupar(pares, limiar=0.5):
    """Agrupa perguntas parecidas (ganancioso, ordem estável).

    Cada pergunta entra no grupo cujo conjunto-semente (palavras da
    primeira pergunta do grupo) tem maior sobreposição ≥ limiar; senão abre
    grupo novo. Determinístico para a mesma entrada.
    """
    if not (0 < limiar <= 1):
        raise ErroFaq("limiar de similaridade precisa estar entre 0 e 1")
    grupos = []
    for pergunta, resposta in pares:
        chaves = palavras_chave(pergunta)
        melhor, melhor_sim = None, 0.0
        for grupo in grupos:
            sim = similaridade(chaves, grupo["semente"])
            if sim > melhor_sim:
                melhor, melhor_sim = grupo, sim
        if melhor is not None and melhor_sim >= limiar:
            melhor["itens"].append((pergunta, resposta))
            melhor["similaridades"].append(round(melhor_sim, 2))
        else:
            grupos.append({"semente": chaves, "itens": [(pergunta, resposta)],
                           "similaridades": [1.0]})
    return grupos


def _mais_comum(textos):
    """Texto mais frequente (empate: o primeiro a atingir o máximo)."""
    contagem = Counter(textos)
    melhor, melhor_n = None, -1
    for texto in textos:
        if contagem[texto] > melhor_n:
            melhor, melhor_n = texto, contagem[texto]
    return melhor, melhor_n


def analisar(bruto, limiar=0.5, minimo=2):
    """Monta a proposta de FAQ + lacunas a partir das conversas."""
    if not isinstance(minimo, int) or minimo < 1:
        raise ErroFaq("mínimo de frequência precisa ser inteiro ≥ 1")
    pares = validar_conversas(bruto)
    grupos = agrupar(pares, limiar)
    cartoes, lacunas = [], []
    for grupo in grupos:
        perguntas = [p for p, _ in grupo["itens"]]
        respostas = [r for _, r in grupo["itens"] if r]
        representativa, vezes = _mais_comum(
            [mascarar_segredos(p) for p in perguntas])
        cartao = {
            "pergunta": representativa,
            "frequencia": len(perguntas),
            "vezes_forma_mais_comum": vezes,
            "palavras_chave": sorted(grupo["semente"]),
            "similaridade_media": round(
                sum(grupo["similaridades"]) / len(grupo["similaridades"]), 2),
            "exemplos": [mascarar_segredos(p) for p in perguntas[:3]],
            "respostas_registradas": len(respostas),
        }
        if respostas:
            resposta, n = _mais_comum([mascarar_segredos(r) for r in respostas])
            cartao["resposta_sugerida"] = resposta
            cartao["vezes_resposta_mais_usada"] = n
            if len(perguntas) >= minimo:
                cartoes.append(cartao)
        else:
            cartao["resposta_sugerida"] = None
            lacunas.append(cartao)
    cartoes.sort(key=lambda c: (-c["frequencia"], c["pergunta"]))
    lacunas.sort(key=lambda c: (-c["frequencia"], c["pergunta"]))
    total = len(pares)
    cobertas = sum(c["frequencia"] for c in cartoes)
    return {
        "data_referencia": DATA_REFERENCIA,
        "limiar_similaridade": limiar,
        "minimo_frequencia": minimo,
        "total_perguntas": total,
        "grupos": len(grupos),
        "faq_proposto": cartoes,
        "lacunas_sem_resposta": lacunas,
        "cobertura_faq": round(cobertas / total, 2) if total else 0.0,
    }


# --- demonstração determinística (conversas fictícias fixas) ---

def _conv(cid, pergunta, resposta=None):
    mensagens = [{"de": "cliente", "texto": pergunta}]
    if resposta:
        mensagens.append({"de": "atendente", "texto": resposta})
    return {"id": cid, "mensagens": mensagens}


_R_HORARIO = "Funcionamos de segunda a sábado, das 8h às 18h."
_R_ENTREGA = "Entregamos em 1–2 dias úteis na cidade e 3–7 no resto do país."
_R_TROCA = "Você tem 30 dias para trocar com a nota e a embalagem."
_R_PIX = "Aceitamos Pix com aprovação na hora."

DEMO_CONVERSAS = [
    _conv("c01", "Qual o horário de funcionamento?", _R_HORARIO),
    _conv("c02", "Que horas vocês abrem e fecham? Qual o horário?", _R_HORARIO),
    _conv("c03", "horario de funcionamento no sabado?", _R_HORARIO),
    _conv("c04", "Qual o prazo de entrega do pedido?", _R_ENTREGA),
    _conv("c05", "Qual o prazo da entrega para minha cidade?", _R_ENTREGA),
    _conv("c06", "Vocês entregam em quantos dias? Qual o prazo de entrega?", _R_ENTREGA),
    _conv("c07", "Como faço para trocar um produto?", _R_TROCA),
    _conv("c08", "Posso trocar o produto que comprei?", _R_TROCA),
    _conv("c09", "Vocês aceitam pix?", _R_PIX),
    _conv("c10", "Aceitam pagamento por pix?", _R_PIX),
    _conv("c11", "Vocês fazem entrega para outro estado?"),
    _conv("c12", "Entregam para outro estado?"),
    _conv("c13", "Tem estacionamento no local?"),
    _conv("c14", "Meu e-mail é marina@exemplo.com, vocês mandam a nota por e-mail?"),
]


def demo():
    return analisar({"conversas": DEMO_CONVERSAS})


def relatorio_demo(resultado=None):
    r = resultado or demo()
    linhas = [
        "ARA 666 · FAQ Automático — demonstração (offline, conversas fictícias)",
        "Cartões pregados no quadro de cortiça, direto das conversas reais.",
        f"Data de referência: {r['data_referencia']} · limiar de similaridade "
        f"{r['limiar_similaridade']} · mínimo {r['minimo_frequencia']} ocorrências",
        "",
        f"Perguntas analisadas: {r['total_perguntas']} · grupos: {r['grupos']} · "
        f"cobertura do FAQ proposto: {round(r['cobertura_faq'] * 100)}%",
        "",
        "FAQ proposto (pergunta · frequência · resposta mais usada):",
    ]
    for i, c in enumerate(r["faq_proposto"], 1):
        linhas.append(f"  {i}. [{c['frequencia']}x] {c['pergunta']}")
        linhas.append(f"     → {c['resposta_sugerida']} "
                      f"(resposta usada {c['vezes_resposta_mais_usada']}x de "
                      f"{c['respostas_registradas']})")
    linhas += ["", "Lacunas sem resposta (a equipe ainda precisa responder):"]
    for c in r["lacunas_sem_resposta"]:
        linhas.append(f"  [{c['frequencia']}x] {c['pergunta']}")
    linhas += ["", "Nada saiu desta máquina: agrupamento local por "
               "similaridade de palavras, sem IA e sem rede."]
    return "\n".join(linhas) + "\n"


def faq_markdown(resultado):
    """Exporta o FAQ proposto em Markdown pronto para publicar."""
    linhas = ["# Perguntas frequentes", "",
              f"_Gerado pelo ARA 666 a partir de {resultado['total_perguntas']} "
              f"perguntas de conversas locais (referência "
              f"{resultado['data_referencia']}). Revise antes de publicar._", ""]
    for c in resultado["faq_proposto"]:
        linhas += [f"## {c['pergunta']}", "", c["resposta_sugerida"], ""]
    if resultado["lacunas_sem_resposta"]:
        linhas += ["<!-- Lacunas sem resposta (não publicar):"]
        for c in resultado["lacunas_sem_resposta"]:
            linhas.append(f"  [{c['frequencia']}x] {c['pergunta']}")
        linhas += ["-->"]
    return "\n".join(linhas) + "\n"


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def grafico_svg(resultado=None):
    """SVG determinístico: frequência dos cartões do FAQ e das lacunas."""
    r = resultado or demo()
    barras = [(c["pergunta"], c["frequencia"], "#2e7d6b")
              for c in r["faq_proposto"]]
    barras += [(c["pergunta"], c["frequencia"], "#b5533c")
               for c in r["lacunas_sem_resposta"]]
    maior = max([b[1] for b in barras] + [1])
    altura = 110 + len(barras) * 36 + 70
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{altura}" '
        f'viewBox="0 0 820 {altura}" font-family="Georgia, serif">',
        f'<rect width="820" height="{altura}" fill="#e8dcc4"/>',
        '<text x="36" y="44" font-size="24" fill="#3d2c17">'
        "ARA 666 · cartões do quadro de cortiça</text>",
        f'<text x="36" y="70" font-size="14" fill="#7a6440">demo local: '
        f"{r['total_perguntas']} perguntas · {len(r['faq_proposto'])} cartões de FAQ · "
        f"{len(r['lacunas_sem_resposta'])} lacunas · cobertura "
        f"{round(r['cobertura_faq'] * 100)}%</text>",
    ]
    y = 100
    for rotulo, valor, cor in barras:
        curto = rotulo if len(rotulo) <= 44 else rotulo[:43] + "…"
        largura = round(300 * valor / maior)
        partes.append(
            f'<circle cx="48" cy="{y + 11}" r="6" fill="#b03a3a" '
            f'stroke="#6e2222"/>'
            f'<text x="64" y="{y + 16}" font-size="13.5" fill="#3d2c17">'
            f"{_esc(curto)}</text>"
            f'<rect x="480" y="{y}" width="{max(largura, 3)}" height="22" '
            f'rx="3" fill="{cor}"/>'
            f'<text x="{490 + max(largura, 3)}" y="{y + 16}" font-size="13.5" '
            f'fill="#3d2c17">{valor}x</text>')
        y += 36
    partes.append(
        f'<text x="36" y="{y + 28}" font-size="13" fill="#7a6440">verde = '
        "cartão de FAQ com resposta · vermelho = lacuna sem resposta · "
        "agrupamento local, sem IA</text></svg>")
    return "\n".join(partes) + "\n"
