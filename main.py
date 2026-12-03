from collections import deque
import heapq
import html
import json
from pathlib import Path

from bibgrafo.grafo_lista_adj_nao_dir import GrafoListaAdjacenciaNaoDirecionado


ARQUIVO_MAPA = Path(__file__).with_name("mapa.json")
CRITERIOS = ("tempo", "energia", "risco")
HABITANTES = {
    "Aurora": 40000,
    "Brasa": 6000,
    "Cinza": 9000,
    "Delta": 12000,
    "Eco": 4000,
    "Farol": 2000,
    "Gávea": 15000,
    "Hélice": 8000,
    "Íris": 20000,
    "Jade": 5000,
}


def carregar_mapa(arquivo=ARQUIVO_MAPA):
    """Lê as estações e os três custos de cada portal do arquivo JSON."""
    with open(arquivo, encoding="utf-8") as dados:
        registros = json.load(dados)

    mapa = GrafoListaAdjacenciaNaoDirecionado()
    for estacao in registros["estacoes"]:
        mapa.adiciona_vertice(estacao)

    for portal in registros["portais"]:
        peso = {criterio: portal[criterio] for criterio in CRITERIOS}
        mapa.adiciona_aresta(
            portal["id"], portal["estacao_1"], portal["estacao_2"], peso
        )

    return mapa


def _estacoes(mapa):
    return [vertice.rotulo for vertice in mapa.vertices]


def _portais_fechados_validos(mapa, portais_fechados):
    fechados = set(portais_fechados or ())
    desconhecidos = fechados - set(mapa.arestas)
    if desconhecidos:
        raise ValueError(f"Portal desconhecido: {', '.join(sorted(desconhecidos))}")
    return fechados


def vizinhos(mapa, estacao, portais_fechados=None):
    """Devolve os rótulos das estações ligadas diretamente à estação."""
    fechados = _portais_fechados_validos(mapa, portais_fechados)
    resultado = []
    for portal in mapa.arestas.values():
        if portal.rotulo in fechados:
            continue
        if portal.v1.rotulo == estacao:
            resultado.append(portal.v2.rotulo)
        elif portal.v2.rotulo == estacao:
            resultado.append(portal.v1.rotulo)
    return resultado


def grau(mapa, estacao, portais_fechados=None):
    return len(vizinhos(mapa, estacao, portais_fechados))


def alcancaveis(mapa, origem):
    if origem not in _estacoes(mapa):
        raise ValueError(f"Estação desconhecida: {origem}")

    visitadas = {origem}
    resultado = []
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for vizinha in vizinhos(mapa, atual):
            if vizinha not in visitadas:
                visitadas.add(vizinha)
                resultado.append(vizinha)
                fila.append(vizinha)
    return resultado


def alcancaveis_em(mapa, origem, k):
    if origem not in _estacoes(mapa):
        raise ValueError(f"Estação desconhecida: {origem}")
    if k < 0:
        raise ValueError("O número de saltos não pode ser negativo.")

    visitadas = {origem}
    resultado = []
    fila = deque([(origem, 0)])
    while fila:
        atual, saltos = fila.popleft()
        if saltos == k:
            continue
        for vizinha in vizinhos(mapa, atual):
            if vizinha not in visitadas:
                visitadas.add(vizinha)
                resultado.append(vizinha)
                fila.append((vizinha, saltos + 1))
    return resultado


def menor_custo(mapa, origem, destino, criterio):
    """Usa Dijkstra e devolve (caminho, custo); caminho vazio significa sem rota."""
    if criterio not in CRITERIOS:
        raise ValueError(f"Critério inválido: {criterio}")
    estacoes = _estacoes(mapa)
    if origem not in estacoes or destino not in estacoes:
        raise ValueError("A origem e o destino devem ser estações existentes.")

    custos = {estacao: float("inf") for estacao in estacoes}
    anteriores = {origem: None}
    custos[origem] = 0
    fila = [(0, origem)]

    while fila:
        custo_atual, atual = heapq.heappop(fila)
        if custo_atual != custos[atual]:
            continue
        if atual == destino:
            break

        for portal in mapa.arestas.values():
            if portal.v1.rotulo == atual:
                vizinha = portal.v2.rotulo
            elif portal.v2.rotulo == atual:
                vizinha = portal.v1.rotulo
            else:
                continue

            novo_custo = custo_atual + portal.peso[criterio]
            if novo_custo < custos[vizinha]:
                custos[vizinha] = novo_custo
                anteriores[vizinha] = atual
                heapq.heappush(fila, (novo_custo, vizinha))

    if destino not in anteriores:
        return [], None

    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = anteriores[atual]
    caminho.reverse()
    return caminho, custos[destino]


def rota_menos_saltos(
    mapa, origem, destino, criterio="tempo", portais_fechados=None
):
    """Busca o menor número de portais e soma o critério escolhido nesse caminho."""
    if criterio not in CRITERIOS:
        raise ValueError(f"Critério inválido: {criterio}")
    estacoes = _estacoes(mapa)
    if origem not in estacoes or destino not in estacoes:
        raise ValueError("A origem e o destino devem ser estações existentes.")
    fechados = _portais_fechados_validos(mapa, portais_fechados)

    anteriores = {origem: None}
    custo_caminho = {origem: 0}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        if atual == destino:
            break
        for portal in mapa.arestas.values():
            if portal.rotulo in fechados:
                continue
            if portal.v1.rotulo == atual:
                vizinha = portal.v2.rotulo
            elif portal.v2.rotulo == atual:
                vizinha = portal.v1.rotulo
            else:
                continue
            if vizinha not in anteriores:
                anteriores[vizinha] = atual
                custo_caminho[vizinha] = (
                    custo_caminho[atual] + portal.peso[criterio]
                )
                fila.append(vizinha)

    if destino not in anteriores:
        return [], None

    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = anteriores[atual]
    caminho.reverse()
    return caminho, custo_caminho[destino]


def melhor_rota(mapa, origem, destino, criterio):
    """Calcula a rota pelo critério solicitado (ou por menos saltos)."""
    if criterio == "saltos":
        return rota_menos_saltos(mapa, origem, destino)
    return menor_custo(mapa, origem, destino, criterio)


def totais_rota(mapa, caminho):
    totais = {criterio: 0 for criterio in CRITERIOS}
    for origem, destino in zip(caminho, caminho[1:]):
        for portal in mapa.arestas.values():
            extremos = {portal.v1.rotulo, portal.v2.rotulo}
            if extremos == {origem, destino}:
                for criterio in CRITERIOS:
                    totais[criterio] += portal.peso[criterio]
                break
        else:
            raise ValueError(f"Não existe portal entre {origem} e {destino}.")
    return totais


def _isoladas_com_fechados(mapa, fechados):
    fila = deque(["Aurora"])
    visitadas = {"Aurora"}
    while fila:
        atual = fila.popleft()
        for aresta in mapa.arestas.values():
            if aresta.rotulo in fechados:
                continue
            if aresta.v1.rotulo == atual:
                vizinha = aresta.v2.rotulo
            elif aresta.v2.rotulo == atual:
                vizinha = aresta.v1.rotulo
            else:
                continue
            if vizinha not in visitadas:
                visitadas.add(vizinha)
                fila.append(vizinha)

    return [estacao for estacao in _estacoes(mapa) if estacao not in visitadas]


def isoladas_se_cair(mapa, portal, portais_fechados=None):
    """Devolve quem fica sem acesso a Aurora após a queda simulada do portal."""
    if portal not in mapa.arestas:
        raise ValueError(f"Portal desconhecido: {portal}")
    fechados = _portais_fechados_validos(mapa, portais_fechados) | {portal}
    return _isoladas_com_fechados(mapa, fechados)


def relatorio_portais_criticos(mapa, portais_fechados=None):
    fechados = _portais_fechados_validos(mapa, portais_fechados)
    relatorio = []
    portais = sorted(
        mapa.arestas.values(), key=lambda aresta: int(aresta.rotulo[1:])
    )
    for portal in portais:
        isoladas = isoladas_se_cair(mapa, portal.rotulo, fechados)
        habitantes = sum(HABITANTES[estacao] for estacao in isoladas)
        relatorio.append((portal.rotulo, isoladas, habitantes))
    return relatorio


def rede_minima_energia(mapa, portais_fechados=None):
    """Devolve os portais e o custo da árvore geradora mínima por energia."""
    fechados = _portais_fechados_validos(mapa, portais_fechados)
    pai = {estacao: estacao for estacao in _estacoes(mapa)}

    def encontrar(estacao):
        if pai[estacao] != estacao:
            pai[estacao] = encontrar(pai[estacao])
        return pai[estacao]

    arestas = sorted(
        (
            portal.peso["energia"],
            portal.rotulo,
            portal.v1.rotulo,
            portal.v2.rotulo,
        )
        for portal in mapa.arestas.values()
        if portal.rotulo not in fechados
    )
    escolhidos = []
    energia_total = 0
    for energia, rotulo, origem, destino in arestas:
        grupo_origem = encontrar(origem)
        grupo_destino = encontrar(destino)
        if grupo_origem != grupo_destino:
            escolhidos.append(rotulo)
            energia_total += energia
            pai[grupo_origem] = grupo_destino

    if len({encontrar(estacao) for estacao in pai}) > 1:
        raise ValueError("O mapa não conecta todas as estações.")
    return escolhidos, energia_total


def salvar_mapa_rede_minima(mapa, arquivo=None):
    """Gera um SVG do mapa original destacando em vermelho a rede mínima."""
    arquivo = Path(arquivo) if arquivo else Path(__file__).with_name(
        "mapa_rede_minima.svg"
    )
    portais_escolhidos, energia_total = rede_minima_energia(mapa)
    posicoes = {
        "Aurora": (90, 250),
        "Brasa": (220, 100),
        "Cinza": (220, 400),
        "Delta": (390, 250),
        "Eco": (500, 100),
        "Farol": (540, 380),
        "Gávea": (700, 250),
        "Hélice": (650, 90),
        "Íris": (700, 430),
        "Jade": (540, 500),
    }
    for estacao in _estacoes(mapa):
        if estacao not in posicoes:
            posicoes[estacao] = (100 + 65 * (len(posicoes) % 10), 500)

    linhas = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="580" '
        'viewBox="0 0 840 580">',
        "<rect width=\"100%\" height=\"100%\" fill=\"#f8fafc\"/>",
        '<text x="30" y="38" font-family="Arial" font-size="24" '
        'font-weight="bold" fill="#172554">Rede mínima de emergência</text>',
        '<text x="30" y="64" font-family="Arial" font-size="14" '
        'fill="#475569">Portais destacados em vermelho; rótulo = portal (energia)</text>',
    ]
    for portal in mapa.arestas.values():
        x1, y1 = posicoes[portal.v1.rotulo]
        x2, y2 = posicoes[portal.v2.rotulo]
        escolhido = portal.rotulo in portais_escolhidos
        cor = "#dc2626" if escolhido else "#cbd5e1"
        largura = 4 if escolhido else 2
        meio_x = (x1 + x2) // 2
        meio_y = (y1 + y2) // 2 - 7
        rotulo = html.escape(
            f"{portal.rotulo} ({portal.peso['energia']})"
        )
        linhas.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{cor}" stroke-width="{largura}"/>'
        )
        linhas.append(
            f'<text x="{meio_x}" y="{meio_y}" text-anchor="middle" '
            f'font-family="Arial" font-size="12" fill="#334155">{rotulo}</text>'
        )
    for estacao, (x, y) in posicoes.items():
        if estacao not in _estacoes(mapa):
            continue
        rotulo = html.escape(estacao)
        linhas.append(
            f'<circle cx="{x}" cy="{y}" r="26" fill="#e0e7ff" '
            'stroke="#4338ca" stroke-width="2"/>'
        )
        linhas.append(
            f'<text x="{x}" y="{y + 5}" text-anchor="middle" '
            f'font-family="Arial" font-size="12" font-weight="bold" '
            f'fill="#172554">{rotulo}</text>'
        )
    linhas.append(
        f'<text x="30" y="555" font-family="Arial" font-size="16" '
        f'font-weight="bold" fill="#172554">Total: {energia_total} células de energia</text>'
    )
    linhas.append("</svg>")
    arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return arquivo


def mostrar_rota(mapa, portais_fechados=None):
    origem = input("Estação de origem: ").strip()
    destino = input("Estação de destino: ").strip()
    try:
        caminho, _ = rota_menos_saltos(
            mapa, origem, destino, portais_fechados=portais_fechados
        )
    except ValueError as erro:
        print(f"Consulta inválida: {erro}")
        return
    if not caminho:
        print(f"Não há rota disponível de {origem} a {destino}.")
        return
    print(f"Rota: {' > '.join(caminho)} | saltos: {len(caminho) - 1}")


def mostrar_relatorio_portais(mapa, portais_fechados=None):
    print("\nPortal | Estações isoladas de Aurora | Habitantes isolados")
    print("-" * 70)
    for portal, isoladas, total in relatorio_portais_criticos(
        mapa, portais_fechados
    ):
        estacoes = ", ".join(isoladas) if isoladas else "Nenhuma"
        habitantes = f"{total:,}".replace(",", ".")
        print(f"{portal} | {estacoes} | {habitantes}")
    print(
        "\nRecomendação ao Conselho: priorizar a manutenção do p10. "
        "Sua queda isolaria Gávea, Hélice, Íris e Jade, deixando 48.000 "
        "habitantes sem acesso a Aurora."
    )


def mostrar_isoladas(mapa, portais_fechados=None):
    portal = input("Identificação do portal (ex.: p10): ").strip().lower()
    try:
        isoladas = isoladas_se_cair(mapa, portal, portais_fechados)
    except ValueError as erro:
        print(f"Consulta inválida: {erro}")
        return
    if not isoladas:
        print(f"A queda de {portal} não isola estações de Aurora.")
        return
    total = sum(HABITANTES[estacao] for estacao in isoladas)
    print(f"Estações isoladas: {', '.join(isoladas)}")
    print(f"Habitantes isolados: {total:,}".replace(",", "."))


def mostrar_ranking(mapa, portais_fechados=None):
    ranking = sorted(
        _estacoes(mapa),
        key=lambda estacao: (
            -grau(mapa, estacao, portais_fechados),
            estacao,
        ),
    )
    print("\nRanking | Estação | Portais")
    for posicao, estacao in enumerate(ranking, start=1):
        print(
            f"{posicao} | {estacao} | "
            f"{grau(mapa, estacao, portais_fechados)}"
        )


def mostrar_rede_minima(mapa, portais_fechados=None):
    try:
        portais, energia = rede_minima_energia(mapa, portais_fechados)
    except ValueError as erro:
        print(f"Não foi possível montar uma rede mínima: {erro}")
        return
    arquivo = salvar_mapa_rede_minima(mapa)
    print("Portais da rede mínima: " + ", ".join(portais))
    print(f"Quantidade: {len(portais)} | Energia total: {energia} células")
    print(f"Mapa com os portais destacados: {arquivo}")


def simular_queda(
    mapa, portal, origem="Jade", destino="Aurora", portais_fechados=None
):
    """Simula uma pane temporária, sem alterar o arquivo mapa.json."""
    if portal not in mapa.arestas:
        raise ValueError(f"Portal desconhecido: {portal}")
    fechados = _portais_fechados_validos(mapa, portais_fechados) | {portal}
    isoladas = _isoladas_com_fechados(mapa, fechados)
    caminho, _ = rota_menos_saltos(
        mapa, origem, destino, portais_fechados=fechados
    )
    return isoladas, caminho


def menu(mapa):
    print("NavegaÍris — apoio à decisão da Conselheira Lira")
    portais_fechados = set()
    while True:
        print("\n1. Encontrar rota com menos saltos")
        print("2. Ver relatório de portais críticos")
        print("3. Ver quem fica isolado se um portal cair")
        print("4. Ver ranking das estações mais conectadas")
        print("5. Desafio: mostrar a rede mínima de emergência")
        print("6. Simular queda/reabertura de portal (consulta-surpresa)")
        print("0. Sair")
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "0":
            print("Até logo.")
            return
        if opcao == "1":
            mostrar_rota(mapa, portais_fechados)
        elif opcao == "2":
            mostrar_relatorio_portais(mapa, portais_fechados)
        elif opcao == "3":
            mostrar_isoladas(mapa, portais_fechados)
        elif opcao == "4":
            mostrar_ranking(mapa, portais_fechados)
        elif opcao == "5":
            mostrar_rede_minima(mapa, portais_fechados)
        elif opcao == "6":
            portal = input("Portal que caiu ou voltou (ex.: p10): ").strip().lower()
            if portal not in mapa.arestas:
                print(f"Portal desconhecido: {portal}")
                continue
            if portal in portais_fechados:
                portais_fechados.remove(portal)
                print(f"{portal} reaberto. A simulação é apenas desta execução.")
                continue

            portais_fechados.add(portal)
            print(f"{portal} marcado como fora de operação nesta execução.")
            if portal == "p10":
                print("Resposta T4 — Jade até Aurora:")
                try:
                    isoladas, caminho = simular_queda(
                        mapa, portal, portais_fechados=portais_fechados
                    )
                except ValueError as erro:
                    print(f"Consulta inválida: {erro}")
                    continue
                if isoladas:
                    pessoas = sum(HABITANTES[estacao] for estacao in isoladas)
                    print(f"Isoladas de Aurora: {', '.join(isoladas)}")
                    print(f"Habitantes isolados: {pessoas:,}".replace(",", "."))
                if caminho:
                    print(
                        f"Rota disponível: {' > '.join(caminho)} "
                        f"| saltos: {len(caminho) - 1}"
                    )
                else:
                    print("Não existe rota de Jade até Aurora com p10 fora de operação.")
            else:
                isoladas = _isoladas_com_fechados(mapa, portais_fechados)
                if isoladas:
                    pessoas = sum(HABITANTES[estacao] for estacao in isoladas)
                    print(f"Isoladas de Aurora: {', '.join(isoladas)}")
                    print(f"Habitantes isolados: {pessoas:,}".replace(",", "."))
                else:
                    print("Nenhuma estação ficou isolada de Aurora.")
        else:
            print("Opção inválida. Escolha uma opção de 0 a 6.")


def main():
    menu(carregar_mapa())


if __name__ == "__main__":
    main()
