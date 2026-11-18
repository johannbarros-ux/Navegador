from bibgrafo.vertice import Vertice
from bibgrafo.aresta import Aresta, ArestaDirecionada
from bibgrafo.grafo_lista_adj_nao_dir import GrafoListaAdjacenciaNaoDirecionado
from bibgrafo.grafo_lista_adj_dir import GrafoListaAdjacenciaDirecionado
from bibgrafo.grafo_matriz_adj_nao_dir import GrafoMatrizAdjacenciaNaoDirecionado
from bibgrafo.grafo_matriz_adj_dir import GrafoMatrizAdjacenciaDirecionado
from bibgrafo.grafo_builder import GrafoBuilder
from bibgrafo.grafo_json import GrafoJSON
from bibgrafo.grafo_errors import *

def vizinhos(estacao):
    lista_vizinhos = []

    for portal in mapa.arestas.values():
        if portal.v1.rotulo == estacao:
            lista_vizinhos.append(portal.v2.rotulo)
        elif portal.v2.rotulo == estacao:
            lista_vizinhos.append(portal.v1.rotulo)

    return lista_vizinhos
def qntportal(estacao):
    return len(vizinhos(estacao))

def alcancaveis(estacao_inicial):
    visitadas = []
    fila = [estacao_inicial]

    while len(fila) > 0:
        atual = fila.pop(0)

        if atual not in visitadas:
            visitadas.append(atual)

            for vizinho in vizinhos(atual):
                if vizinho not in visitadas:
                    fila.append(vizinho)

    visitadas.remove(estacao_inicial)

    return visitadas


def tempo(origem, destino):
    distancias = {}
    anteriores = {}
    visitadas = []

    for estacao in mapa.vertices:
        distancias[estacao] = float("inf")
        anteriores[estacao] = None

    distancias[origem] = 0

    while len(visitadas) < len(mapa.vertices):
        atual = None

        for estacao in mapa.vertices:
            if estacao not in visitadas:
                if atual == None or distancias[estacao] < distancias[atual]:
                    atual = estacao

        if atual == None or distancias[atual] == float("inf"):
            break

        visitadas.append(atual)

        if atual == destino:
            break

        for vizinho in vizinhos(atual):
            if vizinho not in visitadas:
                for portal in mapa.arestas.values():
                    if (portal.v1.rotulo == atual and portal.v2.rotulo == vizinho) or (portal.v2.rotulo == atual and portal.v1.rotulo == vizinho):
                        peso = portal.peso["tempo"]

                novo_custo = distancias[atual] + peso

                if novo_custo < distancias[vizinho]:
                    distancias[vizinho] = novo_custo
                    anteriores[vizinho] = atual

    if distancias[destino] == float("inf"):
        return [], 0

    caminho = []
    atual = destino

    while atual != None:
        caminho.insert(0, atual)
        atual = anteriores[atual]

    return caminho, distancias[destino]


def alcancaveis_em(mapa, origem, k):
    visitadas = []
    fila = [(origem, k)]

    while (len(fila) > 0):
        atual, passos = fila.pop()

        if (atual not in visitadas) and (passos >= 0):
            visitadas.append(atual)

            for vizinho in vizinhos(atual):
                if (vizinho not in visitadas):
                    fila.append((vizinho, passos-1))
    visitadas.remove(origem)

    return visitadas
def energia(origem, destino):
    distancias = {}
    anteriores = {}
    visitadas = []

    for estacao in mapa.vertices:
        distancias[estacao] = float("inf")
        anteriores[estacao] = None

    distancias[origem] = 0

    while len(visitadas) < len(mapa.vertices):
        atual = None

        for estacao in mapa.vertices:
            if estacao not in visitadas:
                if atual == None or distancias[estacao] < distancias[atual]:
                    atual = estacao

        if atual == None or distancias[atual] == float("inf"):
            break

        visitadas.append(atual)

        if atual == destino:
            break

        for vizinho in vizinhos(atual):
            if vizinho not in visitadas:
                for portal in mapa.arestas.values():
                    if (portal.v1.rotulo == atual and portal.v2.rotulo == vizinho) or (portal.v2.rotulo == atual and portal.v1.rotulo == vizinho):
                        peso = portal.peso["energia"]

                novo_custo = distancias[atual] + peso

                if novo_custo < distancias[vizinho]:
                    distancias[vizinho] = novo_custo
                    anteriores[vizinho] = atual

    if distancias[destino] == float("inf"):
        return [], 0

    caminho = []
    atual = destino

    while atual != None:
        caminho.insert(0, atual)
        atual = anteriores[atual]

    return caminho, distancias[destino]


def perigo(origem, destino):
    distancias = {}
    anteriores = {}
    visitadas = []

    for estacao in mapa.vertices:
        distancias[estacao] = float("inf")
        anteriores[estacao] = None

    distancias[origem] = 0

    while len(visitadas) < len(mapa.vertices):
        atual = None

        for estacao in mapa.vertices:
            if estacao not in visitadas:
                if atual == None or distancias[estacao] < distancias[atual]:
                    atual = estacao

        if atual == None or distancias[atual] == float("inf"):
            break

        visitadas.append(atual)

        if atual == destino:
            break

        for vizinho in vizinhos(atual):
            if vizinho not in visitadas:
                for portal in mapa.arestas.values():
                    if (portal.v1.rotulo == atual and portal.v2.rotulo == vizinho) or (portal.v2.rotulo == atual and portal.v1.rotulo == vizinho):
                        peso = portal.peso["risco"]

                novo_custo = distancias[atual] + peso

                if novo_custo < distancias[vizinho]:
                    distancias[vizinho] = novo_custo
                    anteriores[vizinho] = atual

    if distancias[destino] == float("inf"):
        return [], 0

    caminho = []
    atual = destino

    while atual != None:
        caminho.insert(0, atual)
        atual = anteriores[atual]

    return caminho, distancias[destino]

def menos_saltos(origem, destino):
    fila = [origem]
    anteriores = {origem: None}
    tempos = {origem: 0}

    while len(fila) > 0:
        atual = fila.pop(0)

        if atual == destino:
            break

        for vizinho in vizinhos(atual):
            if vizinho not in anteriores:
                anteriores[vizinho] = atual

                for portal in mapa.arestas.values():
                    if (portal.v1.rotulo == atual and portal.v2.rotulo == vizinho) or (portal.v2.rotulo == atual and portal.v1.rotulo == vizinho):
                        tempos[vizinho] = tempos[atual] + portal.peso["tempo"]

                fila.append(vizinho)

    if destino not in anteriores:
        return [], 0

    caminho = []
    atual = destino

    while atual != None:
        caminho.insert(0, atual)
        atual = anteriores[atual]

    return caminho, tempos[destino]

def melhor_rota(origem, destino, criterio):
    if criterio == "tempo":
        return tempo(origem, destino)

    elif criterio == "energia":
        return energia(origem, destino)

    elif criterio == "risco":
        return perigo(origem, destino)

    else:
        print("Critério inválido")
        return [], 0


mapa = GrafoListaAdjacenciaNaoDirecionado()
mapa.adiciona_vertice("Aurora")
mapa.adiciona_vertice("Brasa")
mapa.adiciona_vertice("Cinza")
mapa.adiciona_vertice("Delta")
mapa.adiciona_vertice("Eco")
mapa.adiciona_vertice("Farol")
mapa.adiciona_vertice("Gávea")
mapa.adiciona_vertice("Hélice")
mapa.adiciona_vertice("Íris")
mapa.adiciona_vertice("Jade")
mapa.adiciona_aresta("p1", "Aurora", "Brasa", {"tempo": 4, "energia": 3, "risco": 2})
mapa.adiciona_aresta("p2", "Aurora", "Cinza", {"tempo": 2, "energia": 6, "risco": 1})
mapa.adiciona_aresta("p3", "Brasa", "Cinza", {"tempo": 1, "energia": 2, "risco": 4})
mapa.adiciona_aresta("p4", "Brasa", "Delta", {"tempo": 5, "energia": 2, "risco": 3})
mapa.adiciona_aresta("p5", "Cinza", "Delta", {"tempo": 8, "energia": 3, "risco": 1})
mapa.adiciona_aresta("p6", "Cinza", "Eco", {"tempo": 3, "energia": 5, "risco": 3})
mapa.adiciona_aresta("p7", "Delta", "Eco", {"tempo": 2, "energia": 4, "risco": 2})
mapa.adiciona_aresta("p8", "Delta", "Farol", {"tempo": 6, "energia": 2, "risco": 1})
mapa.adiciona_aresta("p9", "Eco", "Farol", {"tempo": 3, "energia": 7, "risco": 5})
mapa.adiciona_aresta("p10", "Farol", "Gávea", {"tempo": 2, "energia": 3, "risco": 2})
mapa.adiciona_aresta("p11", "Gávea", "Hélice", {"tempo": 4, "energia": 2, "risco": 1})
mapa.adiciona_aresta("p12", "Gávea", "Íris", {"tempo": 3, "energia": 4, "risco": 3})
mapa.adiciona_aresta("p13", "Hélice", "Íris", {"tempo": 1, "energia": 1, "risco": 2})
mapa.adiciona_aresta("p14", "Íris", "Jade", {"tempo": 5, "energia": 6, "risco": 4})
mapa.adiciona_aresta("p15", "Hélice", "Jade", {"tempo": 7, "energia": 3, "risco": 1})
'''
#cap number 1: ( mapa feito por codigo)
print(mapa)
for portal in mapa.arestas.values():
    print(portal.rotulo, portal.v1.rotulo, portal.v2.rotulo, portal.peso)
'''

''' 
#cap number 2:

'''
'''
#cap number 3:
'''
print("Olá, seja, bem-vindos e bem-vindas ao sistema de gerenciamento do mapa de estações!")
print("Sistema feito pela empresa jokalu, todos os direitos reservados.")
print("="*50)
print("Viajantante... voce tem a missão de ir de Jade até Aurora, mas qual o melhor caminho? Digite abaixo se você quer")
print("(1) o caminho mais rápido, ")
print("(2) o caminho que gasta menos energia" )
print("(3) o caminho que tem menos risco.")
print("(4) o caminho que tem menos saltos.")
val = int(input("Digite 1, 2, 3 ou 4: "))
if val == 1:
    criterio = "tempo"
elif val == 2:
    criterio = "energia"
elif val == 3:
    criterio = "risco"
elif val == 4:
    criterio = "saltos"
caminho, custo = melhor_rota("Jade", "Aurora", criterio)
print("Melhor caminho:", " -> ".join(caminho), "| saltos:", len(caminho) - 1,"| total:",custo, criterio)