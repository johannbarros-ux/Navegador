# NavegaÍris

Projeto de Teoria dos Grafos para apoiar as decisões da Conselheira Lira na rede
de estações. O NavegaÍris usa `bibgrafo`; os dados das estações e dos portais
estão em `mapa.json`.

## Decisões de produto

- **P1 — Usuário principal:** Conselheira Lira. Descartamos Tainá, Seu Bento e
  a Família Okoye porque a prioridade é identificar os portais importantes e
  as estações que podem ficar isoladas, para orientar as equipes de reparo.
- **P2 — Funcionalidades (10 de 10 créditos):** rota com menos saltos (2),
  relatório/lista de portais críticos (3), consulta de isolamento se um portal
  cair (2), ranking de conectividade (1) e menu no terminal (2). Não incluímos
  rotas por tempo, energia ou risco, totais de rota, rotas alternativas nem
  atualização dinâmica do mapa.
- **P3 — Forma de uso:** perguntas e respostas no terminal, em vez de notebook
  ou boletim PDF, para reunir as consultas em um menu simples.
- **P4 — Resposta de rota:** caminho e quantidade de saltos. Não mostramos tempo
  total, pois essa informação não foi comprada como funcionalidade.
- **P5 — Nome e limites:** NavegaÍris. Não calcula rotas mais rápidas,
  econômicas ou seguras, não monitora automaticamente o estado dos portais e não
  controla viagens. A opção de simulação é manual e temporária; não edita
  `mapa.json`.

## Executar

Instale as dependências com `python -m pip install -r requirements.txt` e rode
`python main.py`. Use o menu para consultar uma rota com menos saltos, o relatório
dos 15 portais, o impacto da queda de um portal ou o ranking de conectividade.
Por exemplo, escolha 3 e informe `p10`: o programa lista as estações isoladas e
seus habitantes.

O menu também inclui duas opções de desafio, fora das cinco funcionalidades
compradas em P2: a rede mínima por energia (capítulo 4), que gera
`mapa_rede_minima.svg`, e a simulação temporária de queda/reabertura (capítulo 6).
O estado simulado só dura até o programa fechar; os dados permanentes continuam
em `mapa.json`.

Para demonstrar T4, escolha 6 e informe `p10`. Sem Kairós no arquivo de dados, o
programa mostra Gávea, Hélice, Íris e Jade isoladas (48.000 habitantes) e avisa
que Jade não alcança Aurora. Se os portais de Kairós da transmissão T3 forem
adicionados ao JSON antes da apresentação, a mesma consulta mostra a rota
alternativa por Kairós. A escolha de P2 excluiu edição permanente do mapa; a
simulação em memória é uma extensão isolada para o desafio-surpresa e deve
aparecer como decisão adicional no Diário.

## Testes

Execute `python -m unittest -v` para validar as principais respostas do mapa.

## Arquivos para a apresentação

- `pagina_produto.pdf`: página de produto de uma folha.
- `recomendacao_conselho.txt`: recomendação do capítulo 4.
- `PREPARACAO_CAPITULOS_4-6.md`: lembrete dos entregáveis e do limite na
  consulta-surpresa.
- `mapa_rede_minima.svg`: mapa gerado pelo programa ao escolher a opção 5.
