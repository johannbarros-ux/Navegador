from collections import deque

from bibgrafo.vertice import Vertice
from bibgrafo.aresta import Aresta, ArestaDirecionada
from bibgrafo.grafo_lista_adj_nao_dir import GrafoListaAdjacenciaNaoDirecionado
from bibgrafo.grafo_lista_adj_dir import GrafoListaAdjacenciaDirecionado
from bibgrafo.grafo_matriz_adj_nao_dir import GrafoMatrizAdjacenciaNaoDirecionado
from bibgrafo.grafo_matriz_adj_dir import GrafoMatrizAdjacenciaDirecionado
from bibgrafo.grafo_builder import GrafoBuilder
from bibgrafo.grafo_json import GrafoJSON
from bibgrafo.grafo_errors import *

def vizinhos(estacao, grafo=None):
    if grafo is None:
        grafo = mapa

    lista_vizinhos = []

    for portal in grafo.arestas.values():
        if portal.v1.rotulo == estacao:
            lista_vizinhos.append(portal.v2.rotulo)
        elif portal.v2.rotulo == estacao:
            lista_vizinhos.append(portal.v1.rotulo)

    return lista_vizinhos
def qntportal(estacao):
    return len(vizinhos(estacao))


def alcancaveis(estacao_inicial):
    if estacao_inicial not in {vertice.rotulo for vertice in mapa.vertices}:
        return []

    visitadas = {estacao_inicial}
    resultado = []
    fila = deque([estacao_inicial])

    while fila:
        atual = fila.popleft()
        for vizinho in vizinhos(atual):
            if vizinho not in visitadas:
                visitadas.add(vizinho)
                resultado.append(vizinho)
                fila.append(vizinho)

    return resultado


def alcancaveis_em(grafo, origem, k):
    rotulos = {vertice.rotulo for vertice in grafo.vertices}
    if origem not in rotulos or k <= 0:
        return []

    visitadas = {origem}
    fila = deque([(origem, 0)])
    resultado = []

    while fila:
        atual, passos = fila.popleft()
        if passos == k:
            continue

        for vizinho in vizinhos(atual, grafo):
            if vizinho not in visitadas:
                visitadas.add(vizinho)
                resultado.append(vizinho)
                fila.append((vizinho, passos + 1))

    return resultado


def _menor_custo(origem, destino, criterio):
    rotulos = [vertice.rotulo for vertice in mapa.vertices]
    if origem not in rotulos or destino not in rotulos:
        return [], 0

    distancias = {estacao: float("inf") for estacao in rotulos}
    anteriores = {estacao: None for estacao in rotulos}
    nao_visitadas = set(rotulos)
    distancias[origem] = 0

    while nao_visitadas:
        atual = min(nao_visitadas, key=distancias.get)
        if distancias[atual] == float("inf"):
            break

        nao_visitadas.remove(atual)
        if atual == destino:
            break

        for portal in mapa.arestas.values():
            if portal.v1.rotulo == atual:
                vizinho = portal.v2.rotulo
            elif portal.v2.rotulo == atual:
                vizinho = portal.v1.rotulo
            else:
                continue

            if vizinho not in nao_visitadas:
                continue

            novo_custo = distancias[atual] + portal.peso[criterio]
            if novo_custo < distancias[vizinho]:
                distancias[vizinho] = novo_custo
                anteriores[vizinho] = atual

    if distancias[destino] == float("inf"):
        return [], 0

    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = anteriores[atual]
    caminho.reverse()
    return caminho, distancias[destino]


def tempo(origem, destino):
    return _menor_custo(origem, destino, "tempo")


def energia(origem, destino):
    return _menor_custo(origem, destino, "energia")


def perigo(origem, destino):
    return _menor_custo(origem, destino, "risco")


def menos_saltos(origem, destino):
    rotulos = {vertice.rotulo for vertice in mapa.vertices}
    if origem not in rotulos or destino not in rotulos:
        return [], 0

    fila = deque([origem])
    anteriores = {origem: None}
    tempos = {origem: 0}

    while fila:
        atual = fila.popleft()
        if atual == destino:
            break

        for portal in mapa.arestas.values():
            if portal.v1.rotulo == atual:
                vizinho = portal.v2.rotulo
            elif portal.v2.rotulo == atual:
                vizinho = portal.v1.rotulo
            else:
                continue

            if vizinho not in anteriores:
                anteriores[vizinho] = atual
                tempos[vizinho] = tempos[atual] + portal.peso["tempo"]
                fila.append(vizinho)

    if destino not in anteriores:
        return [], 0

    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = anteriores[atual]
    caminho.reverse()
    return caminho, tempos[destino]


def melhor_rota(origem, destino, criterio):
    if criterio == "tempo":
        return tempo(origem, destino)

    elif criterio == "energia":
        return energia(origem, destino)

    elif criterio == "risco":
        return perigo(origem, destino)

    elif criterio == "saltos":
        return menos_saltos(origem, destino)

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

mapa_dados = GrafoJSON.grafo_to_json(mapa, "mapa_galatico.json")
mapa = GrafoJSON.json_to_grafo("mapa_galatico.json", GrafoListaAdjacenciaNaoDirecionado())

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
print("Sistema feito pela empresa lujoka, todos os direitos reservados.")
print("")
print("="*100)
print("")
print("Viajantante... voce tem a missão de transportar as joias do infinito, mas qual o melhor caminho? Digite abaixo se você quer")
print("(1) o caminho mais rápido, ")
print("(2) o caminho que gasta menos energia" )
print("(3) o caminho que tem menos risco.")
print("(4) o caminho que tem menos saltos.")
val = input("Digite 1, 2, 3 ou 4: ")
if val == "1":
    criterio = "tempo"
elif val == "2":
    criterio = "energia"
elif val == "3":
    criterio = "risco"
elif val == "4":
    criterio = "saltos"
else:
    print("Opção inválida. Digite 1, 2, 3 ou 4.")
print("Olá, querido viajante. Aqui está o mapa!")
for estacao in mapa_dados["n"]:
    vizin = vizinhos(estacao)
    grau = qntportal(estacao)
    print("\033[35m{}\033[0m | \033[34m{}\033[0m | \033[36m{}\033[0m".format(estacao, vizin, grau))
print("\nEstações alcançáveis a partir de Aurora:", *alcancaveis("Aurora"), "\n\n" + ("="*50) + "\n")
origem = input("Digite a origem: ").capitalize()
destino = input("Digite o nome do destino: ").capitalize()
 

if criterio is not None:
    caminho, custo = melhor_rota(origem, destino, criterio)
    if criterio == "saltos":
        print(
            "Melhor caminho:",
            " -> ".join(caminho),
            "| saltos:",
            len(caminho) - 1,
            "| tempo total:",
            custo,
        )
    else:
        print(
            "Melhor caminho:",
            " -> ".join(caminho),
            "| saltos:",
            len(caminho) - 1,
            "| total:",
            custo,
            criterio,
        )