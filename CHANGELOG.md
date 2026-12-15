# Changelog

## 1.0.0 — 2026-12-15

- Lançamento do ARA 666 FAQ Automático: perguntas frequentes
  geradas das conversas reais, em Python (só stdlib, zero
  dependências), local e privado.
- Agrupamento por similaridade de palavras: normalização sem
  acentos, remoção de palavras vazias, radical simples por sufixo
  (entrega/entregam/troca/trocar casam) e coeficiente de
  sobreposição entre conjuntos de palavras-chave, com limiar
  ajustável.
- Cada grupo vira um cartão de FAQ proposto: pergunta
  representativa (forma mais comum), frequência, exemplos,
  palavras-chave, similaridade média e a resposta mais usada pelos
  atendentes. Grupo sem nenhuma resposta vira lacuna — a lista do
  que a equipe ainda precisa responder. Cobertura do FAQ sobre o
  total de perguntas.
- Entrada em JSON de conversas locais (cliente/atendente) ou pares
  pergunta/resposta; exportação do FAQ em Markdown com as lacunas
  comentadas no fim; segredos mascarados em toda saída.
- Interface-objeto: quadro de avisos de cortiça com moldura de
  madeira — cartões de pergunta pregados com percevejos coloridos
  em ângulos variados, fio vermelho entre cartões, lacunas em
  cartões rasgados e cartão pautado para colar conversas novas.
  Servidor só em `127.0.0.1:6660`, com API JSON (`/api/health`,
  `/api/demo`, `POST /api/analisar`).
- CLI com `demo` determinística offline, `analisar`, `exportar`,
  `grafico`, `serve`, `--version` e `--help`.
