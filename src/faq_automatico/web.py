"""UI-objeto do ARA 666: quadro de avisos de cortiça com moldura de
madeira, cartões de pergunta pregados com percevejos coloridos em
ângulos variados, fio vermelho ligando cartões do mesmo grupo à
frequência, cartões de lacuna rasgados e um cartão pautado para colar
conversas novas. Sem colunas: é um quadro, não um kanban.
HTML/CSS/JS inline, sem CDN; o JS chama POST /api/analisar.
"""

import json

from . import core

# Posições/ângulos fixos dos cartões no quadro (determinístico).
_LUGARES = [
    (2, 3, -2), (35, 2, 1.5), (67, 4, -1), (4, 38, 2), (37, 36, -2.5),
    (68, 39, 1), (3, 70, -1.5), (36, 68, 2), (67, 71, -2),
]
_CORES_PERCEVEJO = ["#b03a3a", "#2e7d6b", "#c9932b", "#3a6ea5", "#8e2f4f"]


def _cartoes_html(resultado):
    itens = ([(c, False) for c in resultado["faq_proposto"]]
             + [(c, True) for c in resultado["lacunas_sem_resposta"]])
    partes = []
    for i, (c, lacuna) in enumerate(itens):
        x, y, giro = _LUGARES[i % len(_LUGARES)]
        cor = _CORES_PERCEVEJO[i % len(_CORES_PERCEVEJO)]
        classe = "cartao lacuna" if lacuna else "cartao"
        selo = ('<span class="selo lacuna-selo">SEM RESPOSTA</span>' if lacuna
                else f'<span class="selo">{c["frequencia"]}x nas conversas</span>')
        resposta = (f'<p class="resposta">{core._esc(c["resposta_sugerida"])}</p>'
                    if c["resposta_sugerida"]
                    else '<p class="resposta vazia">ninguém respondeu ainda — '
                         'a equipe precisa escrever esta.</p>')
        exemplos = "".join(f"<li>{core._esc(e)}</li>" for e in c["exemplos"][1:])
        partes.append(
            f'<article class="{classe}" style="left:{x}%;top:{y}%;'
            f'transform:rotate({giro}deg)">'
            f'<span class="percevejo" style="background:radial-gradient(circle '
            f'at 35% 35%,#ffffff88,{cor} 65%)"></span>'
            f"{selo}<h3>{core._esc(c['pergunta'])}</h3>{resposta}"
            + (f'<ul class="exemplos">{exemplos}</ul>' if exemplos else "")
            + f'<p class="chaves">{" · ".join(core._esc(p) for p in c["palavras_chave"])}</p>'
            "</article>")
    return "\n".join(partes)


def pagina_html(resultado=None):
    resultado = resultado or core.demo()
    dados = json.dumps(resultado, ensure_ascii=False).replace("<", "\\u003c")
    cartoes = _cartoes_html(resultado)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 666 · FAQ Automático</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family: Georgia, "Times New Roman", serif; color:#3d2c17;
    background: repeating-linear-gradient(90deg,#5a4632 0 70px,#54402c 70px 140px);
    padding:24px 14px 44px; }}
  .sala {{ max-width:1080px; margin:0 auto; }}
  .placa {{ text-align:center; color:#f0e2c4; }}
  .placa h1 {{ margin:0; font-size:30px; font-weight:normal; letter-spacing:.03em; }}
  .placa p {{ margin:4px 0 0; font-style:italic; color:#d8c49a; font-size:15px; }}
  .resumo {{ text-align:center; font-family:ui-monospace,Menlo,monospace; font-size:13px;
    color:#e6d3a8; margin:14px 0; }}
  /* ---- quadro de cortiça ---- */
  .quadro {{ position:relative; min-height:760px; border:18px solid #6f4525;
    border-radius:6px; box-shadow: inset 0 0 60px rgba(90,60,25,.55), 0 18px 36px rgba(0,0,0,.5);
    background:
      radial-gradient(circle at 18% 22%, rgba(120,82,40,.35) 0 26px, transparent 27px),
      radial-gradient(circle at 78% 64%, rgba(120,82,40,.3) 0 34px, transparent 35px),
      radial-gradient(circle at 55% 12%, rgba(90,60,25,.28) 0 18px, transparent 19px),
      repeating-linear-gradient(37deg,#c8a06a 0 7px,#bd945c 7px 14px),
      #c19a63; }}
  .fio {{ position:absolute; height:3px; background:#a31621; opacity:.75;
    transform-origin:0 50%; border-radius:2px; pointer-events:none; }}
  .cartao {{ position:absolute; width:30%; min-width:240px; padding:22px 16px 12px;
    background:repeating-linear-gradient(0deg,#fbf4e2 0 25px,#f3ead2 25px 26px);
    border:1px solid #d8c49a; box-shadow:0 8px 16px rgba(60,38,18,.45); }}
  .cartao.lacuna {{ background:repeating-linear-gradient(0deg,#f6e3d8 0 25px,#eed6c8 25px 26px);
    clip-path: polygon(0 0,100% 0,100% 92%,94% 100%,86% 93%,74% 100%,62% 94%,50% 100%,38% 93%,26% 100%,14% 94%,6% 100%,0 93%); }}
  .percevejo {{ position:absolute; top:8px; left:50%; margin-left:-9px; width:18px; height:18px;
    border-radius:50%; border:2px solid rgba(60,38,18,.55);
    box-shadow:0 3px 5px rgba(0,0,0,.4); }}
  .selo {{ display:inline-block; font-family:ui-monospace,Menlo,monospace; font-size:10.5px;
    letter-spacing:.1em; color:#fff8e6; background:#2e7d6b; padding:2px 8px; border-radius:9px; }}
  .lacuna-selo {{ background:#b5533c; }}
  .cartao h3 {{ margin:8px 0 6px; font-size:16.5px; line-height:1.3; font-weight:normal; }}
  .resposta {{ margin:0; font-size:14px; line-height:1.45; color:#5a4632; }}
  .resposta.vazia {{ font-style:italic; color:#9c4a3c; }}
  .exemplos {{ margin:8px 0 0; padding-left:16px; font-size:12.5px; color:#7a6440;
    font-style:italic; }}
  .chaves {{ margin:10px 0 0; font-family:ui-monospace,Menlo,monospace; font-size:10.5px;
    color:#a08a5e; letter-spacing:.06em; }}
  /* ---- cartão de colar conversas ---- */
  .colar {{ margin-top:20px; background:repeating-linear-gradient(0deg,#fbf4e2 0 27px,#f3ead2 27px 28px);
    border:1px solid #d8c49a; border-top:10px dashed #cbbf9c; padding:16px 20px 18px;
    box-shadow:0 10px 22px rgba(0,0,0,.4); }}
  .colar h2 {{ margin:0 0 6px; font-size:17px; font-weight:normal; }}
  .colar p {{ margin:0 0 10px; font-size:14px; color:#5a4632; }}
  .colar textarea {{ width:100%; min-height:110px; font-family:ui-monospace,Menlo,monospace;
    font-size:12.5px; padding:10px; border:1px solid #cbbf9c; background:#fffdf4; color:#3d2c17; }}
  .colar .linha {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-top:12px;
    font-size:14px; }}
  .colar button {{ font-family:inherit; font-size:14.5px; cursor:pointer; padding:9px 18px;
    border:2px solid #4a2d15; border-radius:4px; background:#c9932b; color:#2b1d0e; }}
  .colar input[type=number] {{ width:64px; font-family:inherit; padding:5px; }}
  .erro {{ color:#a31621; font-size:14px; }}
  .rodape {{ text-align:center; color:#c9b18a; font-size:13px; margin-top:18px; font-style:italic; }}
  @media (max-width:860px) {{ .cartao {{ position:static; width:auto; margin:14px; }}
    .quadro {{ min-height:0; padding:8px 0; }} .fio {{ display:none; }} }}
</style>
</head>
<body>
<div class="sala">
  <div class="placa">
    <h1>ARA 666 · FAQ Automático</h1>
    <p>perguntas frequentes geradas das conversas reais — pregadas no quadro de cortiça</p>
  </div>
  <p class="resumo" id="resumo"></p>
  <main class="quadro" id="quadro" aria-label="quadro de cortiça com cartões de perguntas">
    <div class="fio" style="left:17%;top:16%;width:34%;transform:rotate(7deg)"></div>
    <div class="fio" style="left:52%;top:20%;width:32%;transform:rotate(-9deg)"></div>
    <div class="fio" style="left:20%;top:52%;width:36%;transform:rotate(-6deg)"></div>
    <div class="fio" style="left:54%;top:55%;width:30%;transform:rotate(8deg)"></div>
{cartoes}
  </main>
  <section class="colar">
    <h2>Preque suas conversas no quadro</h2>
    <p>Cole o JSON das conversas locais
      (<code>{{"conversas":[{{"mensagens":[{{"de":"cliente","texto":"…"}},
      {{"de":"atendente","texto":"…"}}]}}]}}</code>) e o quadro se reorganiza
      na hora. Nada sai desta máquina.</p>
    <textarea id="entrada" aria-label="JSON das conversas"></textarea>
    <div class="linha">
      <label>limiar de similaridade
        <input id="limiar" type="number" min="0.1" max="1" step="0.05" value="0.5"></label>
      <label>mínimo de ocorrências
        <input id="minimo" type="number" min="1" step="1" value="2"></label>
      <button id="analisar" type="button">repregar o quadro</button>
      <span class="erro" id="erro"></span>
    </div>
  </section>
  <p class="rodape">127.0.0.1:6660 · agrupamento local por similaridade de palavras · sem IA · segredos mascarados</p>
</div>
<script>
const INICIAL = {dados};
const LUGARES = {json.dumps(_LUGARES)};
const CORES = {json.dumps(_CORES_PERCEVEJO)};
const $ = (id) => document.getElementById(id);
function esc(s){{ const d=document.createElement("div"); d.textContent=s; return d.innerHTML; }}
function desenhar(r){{
  $("resumo").textContent = r.total_perguntas + " perguntas · " + r.grupos + " grupos · " +
    r.faq_proposto.length + " cartões de FAQ · " + r.lacunas_sem_resposta.length +
    " lacunas · cobertura do FAQ " + Math.round(r.cobertura_faq * 100) + "%";
  const itens = r.faq_proposto.map(c => [c, false])
    .concat(r.lacunas_sem_resposta.map(c => [c, true]));
  const fios = [...document.querySelectorAll(".fio")].map(f => f.outerHTML).join("");
  $("quadro").innerHTML = fios + itens.map(([c, lacuna], i) => {{
    const [x, y, giro] = LUGARES[i % LUGARES.length];
    const cor = CORES[i % CORES.length];
    const selo = lacuna ? '<span class="selo lacuna-selo">SEM RESPOSTA</span>'
      : '<span class="selo">' + c.frequencia + "x nas conversas</span>";
    const resposta = c.resposta_sugerida
      ? '<p class="resposta">' + esc(c.resposta_sugerida) + "</p>"
      : '<p class="resposta vazia">ninguém respondeu ainda — a equipe precisa escrever esta.</p>';
    const exemplos = c.exemplos.slice(1).length
      ? '<ul class="exemplos">' + c.exemplos.slice(1).map(e => "<li>" + esc(e) + "</li>").join("") + "</ul>" : "";
    return '<article class="cartao' + (lacuna ? " lacuna" : "") + '" style="left:' + x +
      "%;top:" + y + "%;transform:rotate(" + giro + 'deg)">' +
      '<span class="percevejo" style="background:radial-gradient(circle at 35% 35%,#ffffff88,' +
      cor + ' 65%)"></span>' + selo + "<h3>" + esc(c.pergunta) + "</h3>" + resposta + exemplos +
      '<p class="chaves">' + c.palavras_chave.map(esc).join(" · ") + "</p></article>";
  }}).join("");
}}
$("analisar").addEventListener("click", async () => {{
  $("erro").textContent = "";
  let corpo;
  try {{ corpo = JSON.parse($("entrada").value); }}
  catch (e) {{ $("erro").textContent = "JSON inválido: " + e.message; return; }}
  corpo.limiar = parseFloat($("limiar").value);
  corpo.minimo = parseInt($("minimo").value, 10);
  const r = await fetch("/api/analisar", {{ method:"POST",
    headers:{{ "content-type":"application/json" }}, body: JSON.stringify(corpo) }});
  const dados = await r.json();
  if (!r.ok) {{ $("erro").textContent = dados.erro || "erro ao analisar"; return; }}
  desenhar(dados.resultado);
}});
desenhar(INICIAL);
</script>
</body>
</html>
"""
