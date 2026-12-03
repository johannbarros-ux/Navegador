import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from bibgrafo.grafo_lista_adj_nao_dir import GrafoListaAdjacenciaNaoDirecionado
from main import (
    alcancaveis_em,
    carregar_mapa,
    grau,
    isoladas_se_cair,
    melhor_rota,
    menor_custo,
    mostrar_isoladas,
    mostrar_ranking,
    mostrar_rota,
    mostrar_relatorio_portais,
    rede_minima_energia,
    relatorio_portais_criticos,
    rota_menos_saltos,
    totais_rota,
    vizinhos,
)

ARQUIVO_MAPA = Path(__file__).with_name("mapa.json")


class NavegadorTests(unittest.TestCase):
    def setUp(self):
        self.mapa = carregar_mapa()

    def test_funcoes_de_rede(self):
        self.assertEqual(set(vizinhos(self.mapa, "Aurora")), {"Brasa", "Cinza"})
        self.assertEqual(grau(self.mapa, "Cinza"), 4)
        self.assertEqual(
            set(alcancaveis_em(self.mapa, "Aurora", 2)),
            {"Brasa", "Cinza", "Delta", "Eco"},
        )

    def test_rota_mais_segura_e_totais(self):
        caminho, risco = melhor_rota(self.mapa, "Jade", "Aurora", "risco")
        self.assertEqual(
            caminho, ["Jade", "Hélice", "Gávea", "Farol", "Delta", "Cinza", "Aurora"]
        )
        self.assertEqual(risco, 7)
        self.assertEqual(
            totais_rota(self.mapa, caminho),
            {"tempo": 29, "energia": 19, "risco": 7},
        )

    def test_menos_saltos_informa_custo_do_criterio(self):
        caminho, tempo = rota_menos_saltos(self.mapa, "Jade", "Aurora", "tempo")
        self.assertEqual(len(caminho) - 1, 6)
        self.assertEqual(tempo, 25)

    def test_portal_critico_e_rede_minima(self):
        self.assertEqual(
            set(isoladas_se_cair(self.mapa, "p10")),
            {"Gávea", "Hélice", "Íris", "Jade"},
        )
        self.assertEqual(
            next(
                habitantes
                for portal, _, habitantes in relatorio_portais_criticos(self.mapa)
                if portal == "p10"
            ),
            48000,
        )
        portais, energia = rede_minima_energia(self.mapa)
        self.assertEqual(len(portais), 9)
        self.assertEqual(energia, 22)
        self.assertEqual(
            set(portais),
            {"p1", "p3", "p4", "p7", "p8", "p10", "p11", "p13", "p15"},
        )

    def test_estacao_inexistente_e_criterio_invalido_sao_explicitos(self):
        with self.assertRaises(ValueError):
            menor_custo(self.mapa, "Atlantis", "Aurora", "risco")
        with self.assertRaises(ValueError):
            menor_custo(self.mapa, "Jade", "Aurora", "distancia")

    def test_mapa_carrega_pesos_atualizados_do_json(self):
        with open(ARQUIVO_MAPA, encoding="utf-8") as arquivo:
            registros = json.load(arquivo)
        registros["portais"][14]["risco"] = 50

        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8") as arquivo:
            json.dump(registros, arquivo, ensure_ascii=False)
            arquivo.flush()
            mapa_atualizado = carregar_mapa(arquivo.name)

        self.assertEqual(mapa_atualizado.arestas["p15"].peso["risco"], 50)

    def test_sem_p10_nao_ha_rota_de_jade_a_aurora(self):
        mapa_sem_p10 = GrafoListaAdjacenciaNaoDirecionado()
        for estacao in self.mapa.vertices:
            mapa_sem_p10.adiciona_vertice(estacao.rotulo)
        for portal in self.mapa.arestas.values():
            if portal.rotulo != "p10":
                mapa_sem_p10.adiciona_aresta(
                    portal.rotulo,
                    portal.v1.rotulo,
                    portal.v2.rotulo,
                    portal.peso,
                )
        self.assertEqual(
            rota_menos_saltos(mapa_sem_p10, "Jade", "Aurora"),
            ([], None),
        )

    def test_saidas_do_produto_para_capitulos_4_e_5(self):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=["Jade", "Aurora"]):
            with redirect_stdout(saida):
                mostrar_rota(self.mapa)
        self.assertIn("saltos: 6", saida.getvalue())
        self.assertNotIn("tempo", saida.getvalue().lower())

        saida = io.StringIO()
        with redirect_stdout(saida):
            mostrar_relatorio_portais(self.mapa)
        self.assertIn("p10 | Gávea, Hélice, Íris, Jade | 48.000", saida.getvalue())

        saida = io.StringIO()
        with patch("builtins.input", return_value="p10"):
            with redirect_stdout(saida):
                mostrar_isoladas(self.mapa)
        self.assertIn("Habitantes isolados: 48.000", saida.getvalue())

        saida = io.StringIO()
        with redirect_stdout(saida):
            mostrar_ranking(self.mapa)
        linhas = saida.getvalue().splitlines()
        self.assertIn("1 | Cinza | 4", linhas)
        self.assertIn("2 | Delta | 4", linhas)


if __name__ == "__main__":
    unittest.main()
