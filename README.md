# ARA 666 · FAQ Automático

![Demonstração do ARA 666: cartões de pergunta sendo pregados um a um no quadro de cortiça](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 666: quadro de cortiça com cartões de pergunta pregados e fio vermelho">

> **Perguntas frequentes geradas das conversas reais — pregadas no quadro de cortiça.**

O FAQ que a sua equipe deveria ter escrito já está nas conversas que
ela respondeu. O 666 lê um arquivo local de conversas
(cliente × atendente), **agrupa perguntas parecidas por similaridade
de palavras** e propõe os cartões do FAQ: pergunta representativa,
frequência, exemplos e a **resposta mais usada** pelos atendentes.
Grupo que ninguém respondeu vira **lacuna** — a lista honesta do que
ainda falta responder. Tudo **local e privado**, em Python só com a
biblioteca padrão, **zero dependências**, sem IA e sem rede.

## O que ele faz

- **Normalização de verdade**: minúsculas, sem acentos, sem palavras
  vazias (“qual”, “vocês”, “por favor”…) e **radical simples por
  sufixo** — `entrega`, `entregam` e `entregar` viram o mesmo radical;
  `troca` e `trocar` também.
- **Similaridade por sobreposição**: `|A∩B| ÷ min(|A|,|B|)` entre os
  conjuntos de palavras-chave. Pergunta curta (“horário?”) casa com
  a longa (“qual o horário de funcionamento no sábado?”) sem ser
  punida pelo tamanho. Limiar ajustável (`--limiar`, padrão 0,5).
- **Cartões de FAQ propostos**, ordenados por frequência: pergunta
  representativa (a forma mais comum), quantas vezes apareceu,
  exemplos de como os clientes perguntam, palavras-chave do grupo,
  similaridade média e a **resposta mais usada** (com o placar dela:
  “usada 3x de 3”).
- **Lacunas sem resposta**: grupos em que nenhum atendente respondeu
  — inclusive os raros — listados à parte para a equipe escrever a
  resposta. Nada é inventado: sem resposta registrada, sem cartão
  de FAQ.
- **Cobertura**: que fração das perguntas o FAQ proposto responde
  (na demo, 71%).
- **Mínimo de frequência** (`--minimo`, padrão 2): cartão de FAQ só
  com repetição de verdade; lacuna aparece sempre.
- **Exportação em Markdown** (`exportar`) pronta para revisar e
  publicar, com as lacunas comentadas no fim do arquivo.
- **Segredos mascarados** em toda saída: e-mail, CPF, telefone,
  cartão e `token=…` viram `••••` — pergunta com e-mail do cliente
  não vaza para o FAQ.

## A demonstração (offline, valores reais)

A demo usa 14 conversas fictícias fixas (referência 2026-12-15):

```console
$ ./bin/ara666 demo
ARA 666 · FAQ Automático — demonstração (offline, conversas fictícias)
Cartões pregados no quadro de cortiça, direto das conversas reais.
Data de referência: 2026-12-15 · limiar de similaridade 0.5 · mínimo 2 ocorrências

Perguntas analisadas: 14 · grupos: 7 · cobertura do FAQ proposto: 71%

FAQ proposto (pergunta · frequência · resposta mais usada):
  1. [3x] Qual o horário de funcionamento?
     → Funcionamos de segunda a sábado, das 8h às 18h. (resposta usada 3x de 3)
  2. [3x] Qual o prazo de entrega do pedido?
     → Entregamos em 1–2 dias úteis na cidade e 3–7 no resto do país. (resposta usada 3x de 3)
  3. [2x] Como faço para trocar um produto?
     → Você tem 30 dias para trocar com a nota e a embalagem. (resposta usada 2x de 2)
  4. [2x] Vocês aceitam pix?
     → Aceitamos Pix com aprovação na hora. (resposta usada 2x de 2)

Lacunas sem resposta (a equipe ainda precisa responder):
  [2x] Vocês fazem entrega para outro estado?
  [1x] Meu e-mail é •••@•••, vocês mandam a nota por e-mail?
  [1x] Tem estacionamento no local?
```

Repare: “entrega para outro estado” **não** foi engolida pelo grupo
do prazo de entrega — é outra pergunta, e como ninguém respondeu,
virou lacuna. É exatamente o tipo de buraco que um FAQ montado no
achismo esconde.

![Print da interface: quadro de cortiça com cartões pregados, percevejos, fio vermelho e lacunas rasgadas](assets/print.png)

![Gráfico da demo: frequência de cada cartão do FAQ e das lacunas](assets/grafico.svg)

O gráfico é gerado pelo próprio código (`./bin/ara666 grafico`),
byte a byte determinístico — `make check` e o CI conferem com `diff`.

## Como rodar

Requer Python 3.10+. Sem `pip install`:

```console
./bin/ara666 demo                                # demonstração offline
./bin/ara666 analisar exemplo/conversas.json     # agrupa e propõe o FAQ
./bin/ara666 analisar conversas.json --limiar 0.6 --minimo 3 --json
./bin/ara666 exportar exemplo/conversas.json --saida FAQ.md
./bin/ara666 grafico                             # gera assets/grafico.svg
./bin/ara666 serve                               # quadro em http://127.0.0.1:6660/
make test                                        # testes
make check                                       # testes + gráfico com diff + demo + exemplo
```

Formato das conversas (JSON local):

```json
{"conversas": [
  {"id": "c01", "mensagens": [
    {"de": "cliente", "texto": "Qual o horário de funcionamento?"},
    {"de": "atendente", "texto": "Segunda a sábado, das 8h às 18h."}]},
  {"pergunta": "Vocês aceitam pix?", "resposta": "Sim, com aprovação na hora."}
]}
```

Cada mensagem de cliente pareia com a próxima do atendente; pergunta
sem resposta seguinte entra como lacuna em potencial.

## A interface: quadro de avisos de cortiça

Em `http://127.0.0.1:6660/` fica o **quadro de cortiça** com moldura
de madeira: **cartões de pergunta pregados com percevejos coloridos**,
cada um num ângulo próprio, ligados por **fio vermelho**, com selo de
frequência, resposta sugerida, exemplos de como perguntaram e as
palavras-chave do grupo. **Lacunas** são cartões rosados de borda
rasgada com o selo **SEM RESPOSTA**. Embaixo, um cartão pautado para
colar o JSON das suas conversas e repregar o quadro na hora, com
limiar e mínimo ajustáveis. (Sem colunas: é um quadro de avisos, não
um kanban.)

## API JSON (só 127.0.0.1:6660)

| Rota | O que faz |
| --- | --- |
| `GET /api/health` | `{"ok":true,"agente":"ara666","porta":6660,…}` |
| `GET /api/demo` | resultado completo da demonstração |
| `POST /api/analisar` | `{"conversas":[…],"limiar":0.5,"minimo":2}` → FAQ + lacunas |

## Testes

20 testes (`python3 -m unittest discover -s tests`), 100% offline:
núcleo (normalização/radical, similaridade, agrupamento da demo,
resposta mais usada, lacunas, mínimo, pares cliente/atendente,
máscara de segredos, Markdown, gráfico determinístico), servidor
(health/demo/POST/página) e CLI (demo, analisar/exportar no exemplo,
versão).

## Privacidade

Tudo roda **nesta máquina**: servidor só em `127.0.0.1:6660`, sem
CDN, sem telemetria, sem conta. As conversas são lidas do arquivo
que você indicar e nunca enviadas a serviço algum; segredos que
aparecerem nelas são mascarados em qualquer saída. Revise o FAQ
proposto antes de publicar — ele é um rascunho fiel às conversas,
não uma verdade editorial.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
