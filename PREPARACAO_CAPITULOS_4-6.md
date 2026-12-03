# Preparação da apresentação — capítulos 4, 5 e 6

## Capítulo 4 — Portais críticos

- No menu, opção 2, mostrar o levantamento dos 15 portais.
- Destacar o resultado de p10: Gávea, Hélice, Íris e Jade; 48.000 habitantes.
- Mostrar a recomendação em `recomendacao_conselho.txt` e explicar por que a
  equipe recomenda priorizar p10.
- A opção 3 também permite consultar individualmente qualquer portal.
- Para o desafio, escolha a opção 5: ela mostra os nove portais e as 22 células
  da rede mínima e gera `mapa_rede_minima.svg`, com os portais destacados.

## Capítulo 5 — NavegaÍris

- Rodar `python main.py` e demonstrar as quatro consultas compradas em P2.
  As opções 5 e 6 são extras para os desafios dos capítulos 4 e 6.
- Entregar `pagina_produto.pdf`, com nome, usuário, o que faz, o que não faz e
  os 10 créditos discriminados.
- Completar no Diário as decisões P1 a P5 com alternativas e justificativas.

## Capítulo 6 — Conselho

- Preparar uma apresentação oral de 8 minutos e deixar o programa pronto para
  consultas ao vivo.
- Explicar que o produto atende à Conselheira Lira e demonstrar as opções do
  menu.
- Para o desafio T4, escolha a opção 6 e informe `p10`. A simulação mostra as
  estações isoladas e recalcula a rota Jade–Aurora sem editar código nem salvar
  alterações em `mapa.json`.
- Contar uma decisão de que a equipe se orgulha e uma que faria diferente.
- Completar no Diário “O que aconteceu depois” e “Manteríamos?”.

## Transmissões relevantes para a demonstração

- **T4, queda de p10:** no mapa original, Gávea, Hélice, Íris e Jade ficam sem
  acesso a Aurora (48.000 habitantes) e não há rota Jade–Aurora.
- **Se a equipe também incluir T3:** acrescente Kairós e os portais p16 e p17
  ao `mapa.json` antes de iniciar. Ao simular a queda de p10, o programa deve
  encontrar a rota Jade > Kairós > Aurora.
- A simulação de falha é temporária e não modifica o JSON. Registrem no Diário
  que ela foi uma extensão para a consulta-surpresa, não uma substituição da
  escolha P2 de não oferecer edição permanente do mapa.
