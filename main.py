from collections import deque
import heapq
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


def vizinhos(mapa, estacao):
    """Devolve os rótulos das estações ligadas diretamente à estação."""
    resultado = []
    for portal in mapa.arestas.values():
        if portal.v1.rotulo == estacao:
            resultado.append(portal.v2.rotulo)
        elif portal.v2.rotulo == estacao:
            resultado.append(portal.v1.rotulo)
    return resultado


def grau(mapa, estacao):
    return len(vizinhos(mapa, estacao))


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


def rota_menos_saltos(mapa, origem, destino, criterio="tempo"):
    """Busca o menor número de portais e soma o critério escolhido nesse caminho."""
    if criterio not in CRITERIOS:
        raise ValueError(f"Critério inválido: {criterio}")
    estacoes = _estacoes(mapa)
    if origem not in estacoes or destino not in estacoes:
        raise ValueError("A origem e o destino devem ser estações existentes.")

    anteriores = {origem: None}
    custo_caminho = {origem: 0}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        if atual == destino:
            break
        for portal in mapa.arestas.values():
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


def isoladas_se_cair(mapa, portal):
    """Devolve as estações que deixam de alcançar Aurora se o portal cair."""
    if portal not in mapa.arestas:
        raise ValueError(f"Portal desconhecido: {portal}")

    fila = deque(["Aurora"])
    visitadas = {"Aurora"}
    while fila:
        atual = fila.popleft()
        for aresta in mapa.arestas.values():
            if aresta.rotulo == portal:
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


def relatorio_portais_criticos(mapa):
    relatorio = []
    portais = sorted(
        mapa.arestas.values(), key=lambda aresta: int(aresta.rotulo[1:])
    )
    for portal in portais:
        isoladas = isoladas_se_cair(mapa, portal.rotulo)
        habitantes = sum(HABITANTES[estacao] for estacao in isoladas)
        relatorio.append((portal.rotulo, isoladas, habitantes))
    return relatorio


def rede_minima_energia(mapa):
    """Devolve os portais e o custo da árvore geradora mínima por energia."""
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


def mostrar_rota(mapa):
    origem = input("Estação de origem: ").strip()
    destino = input("Estação de destino: ").strip()
    try:
        caminho, _ = rota_menos_saltos(mapa, origem, destino)
    except ValueError as erro:
        print(f"Consulta inválida: {erro}")
        return
    if not caminho:
        print(f"Não há rota disponível de {origem} a {destino}.")
        return
    print(f"Rota: {' > '.join(caminho)} | saltos: {len(caminho) - 1}")


def mostrar_relatorio_portais(mapa):
    print("\nPortal | Estações isoladas de Aurora | Habitantes isolados")
    print("-" * 70)
    for portal, isoladas, total in relatorio_portais_criticos(mapa):
        estacoes = ", ".join(isoladas) if isoladas else "Nenhuma"
        habitantes = f"{total:,}".replace(",", ".")
        print(f"{portal} | {estacoes} | {habitantes}")
    print(
        "\nRecomendação ao Conselho: priorizar a manutenção do p10. "
        "Sua queda isolaria Gávea, Hélice, Íris e Jade, deixando 48.000 "
        "habitantes sem acesso a Aurora."
    )


def mostrar_isoladas(mapa):
    portal = input("Identificação do portal (ex.: p10): ").strip().lower()
    try:
        isoladas = isoladas_se_cair(mapa, portal)
    except ValueError as erro:
        print(f"Consulta inválida: {erro}")
        return
    if not isoladas:
        print(f"A queda de {portal} não isola estações de Aurora.")
        return
    total = sum(HABITANTES[estacao] for estacao in isoladas)
    print(f"Estações isoladas: {', '.join(isoladas)}")
    print(f"Habitantes isolados: {total:,}".replace(",", "."))


def mostrar_ranking(mapa):
    ranking = sorted(_estacoes(mapa), key=lambda estacao: (-grau(mapa, estacao), estacao))
    print("\nRanking | Estação | Portais")
    for posicao, estacao in enumerate(ranking, start=1):
        print(f"{posicao} | {estacao} | {grau(mapa, estacao)}")


def menu(mapa):
    print("NavegaÍris — apoio à decisão da Conselheira Lira")
    while True:
        print("\n1. Encontrar rota com menos saltos")
        print("2. Ver relatório de portais críticos")
        print("3. Ver quem fica isolado se um portal cair")
        print("4. Ver ranking das estações mais conectadas")
        print("0. Sair")
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "0":
            print("Até logo.")
            return
        if opcao == "1":
            mostrar_rota(mapa)
        elif opcao == "2":
            mostrar_relatorio_portais(mapa)
        elif opcao == "3":
            mostrar_isoladas(mapa)
        elif opcao == "4":
            mostrar_ranking(mapa)
        else:
            print("Opção inválida. Escolha uma opção de 0 a 4.")


def main():
    menu(carregar_mapa())


if __name__ == "__main__":
    main()
