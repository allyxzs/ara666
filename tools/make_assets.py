#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (900x560) do ARA 666.

Cena: quadro de avisos de cortiça com moldura de madeira, cartões de
pergunta pregados com percevejos coloridos em ângulos variados, fio
vermelho ligando os cartões e lacunas em cartões rosados rasgados.
No GIF, os cartões vão sendo pregados um a um (dados reais da demo).
Só PIL + fontes DejaVu do sistema; determinístico.
"""
import os
import random
import textwrap

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
W, H = 900, 560

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


# (pergunta, selo, lacuna) — demo real
CARTOES = [
    ("Qual o horário de funcionamento?", "3x nas conversas", False),
    ("Qual o prazo de entrega do pedido?", "3x nas conversas", False),
    ("Como faço para trocar um produto?", "2x nas conversas", False),
    ("Vocês aceitam pix?", "2x nas conversas", False),
    ("Vocês fazem entrega para outro estado?", "SEM RESPOSTA", True),
    ("Tem estacionamento no local?", "SEM RESPOSTA", True),
]
LUGARES = [(56, 108, -2), (332, 100, 1.5), (608, 110, -1),
           (66, 312, 2), (338, 304, -2.5), (612, 314, 1)]
PERCEVEJOS = [(176, 58, 58), (46, 125, 107), (201, 147, 43),
              (58, 110, 165), (142, 47, 79), (176, 58, 58)]


def cartao(pergunta, selo, lacuna, cor_percevejo):
    img = Image.new("RGBA", (250, 176), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fundo = (246, 227, 216) if lacuna else (251, 244, 226)
    linha = (238, 214, 200) if lacuna else (243, 234, 210)
    d.rectangle([4, 4, 246, 172], fill=fundo, outline=(216, 196, 154), width=2)
    for y in range(30, 172, 25):
        d.line([6, y, 244, y], fill=linha, width=2)
    if lacuna:  # borda inferior rasgada
        for x in range(4, 246, 18):
            d.polygon([(x, 172), (x + 9, 160), (x + 18, 172)],
                      fill=(193, 154, 99, 255))
    cor_selo = (181, 83, 60) if lacuna else (46, 125, 107)
    d.rounded_rectangle([16, 16, 16 + 9 * len(selo), 36], radius=9, fill=cor_selo)
    d.text((22, 26), selo, font=fonte(MONO_B, 11), fill=(255, 248, 230),
           anchor="lm")
    y = 52
    for trecho in textwrap.wrap(pergunta, 24)[:3]:
        d.text((16, y), trecho, font=fonte(SERIF_R, 17), fill=(61, 44, 23))
        y += 23
    if lacuna:
        d.text((16, y + 4), "ninguém respondeu ainda…",
               font=fonte(SERIF_R, 13), fill=(156, 74, 60))
    # percevejo
    d.ellipse([116, 4, 134, 22], fill=cor_percevejo, outline=(60, 38, 18), width=2)
    d.ellipse([120, 7, 127, 14], fill=(255, 255, 255))
    return img


def cena(quantos):
    img = Image.new("RGB", (W, H), (90, 70, 50))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 30), "ARA 666 · FAQ Automático", font=fonte(SERIF, 26),
           fill=(240, 226, 196), anchor="mm")
    d.text((W // 2, 58), "14 perguntas · 7 grupos · 4 cartões de FAQ · "
           "3 lacunas · cobertura 71%",
           font=fonte(MONO, 13), fill=(230, 211, 168), anchor="mm")
    # moldura + cortiça granulada
    d.rectangle([28, 76, W - 28, H - 44], fill=(111, 69, 37),
                outline=(74, 45, 21), width=4)
    d.rectangle([46, 94, W - 46, H - 62], fill=(193, 154, 99))
    rng = random.Random(666)
    for _ in range(2600):
        x = rng.randint(48, W - 50)
        y = rng.randint(96, H - 66)
        tom = rng.choice([(176, 138, 84), (208, 170, 112), (160, 122, 72)])
        d.ellipse([x, y, x + rng.randint(2, 6), y + rng.randint(2, 5)], fill=tom)
    # fio vermelho entre os percevejos já pregados
    pontos = [(x + 125, y + 13) for x, y, _ in LUGARES[:quantos]]
    for a, b in zip(pontos, pontos[1:]):
        d.line([a, b], fill=(163, 22, 33), width=3)
    for i in range(quantos):
        pergunta, selo, lacuna = CARTOES[i]
        x, y, giro = LUGARES[i]
        c = cartao(pergunta, selo, lacuna, PERCEVEJOS[i])
        c = c.rotate(giro, expand=True, resample=Image.BICUBIC)
        img.paste(c, (x, y), c)
    d.text((W // 2, H - 22),
           "127.0.0.1:6660 · agrupamento local por similaridade · sem IA · "
           "segredos mascarados",
           font=fonte(SERIF_R, 13), fill=(201, 177, 138), anchor="mm")
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena(len(CARTOES)).save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(n) for n in range(1, len(CARTOES) + 1)]
    quadros.append(cena(len(CARTOES)))
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=1100, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
