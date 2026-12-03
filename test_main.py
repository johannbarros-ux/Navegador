import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from main import (
    alcancaveis_em,
    carregar_mapa,
    grau,
    isoladas_se_cair,
    melhor_rota,
    menu,
    menor_custo,
    mostrar_isoladas,
    mostrar_ranking,
    mostrar_rota,
    mostrar_relatorio_portais,
    rede_minima_energia,
    relatorio_portais_criticos,
    rota_menos_saltos,
    salvar_mapa_rede_minima,
    simular_queda,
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

    def test_t4_com_kairos_tem_rota_alternativa(self):
        with open(ARQUIVO_MAPA, encoding="utf-8") as arquivo:
            registros = json.load(arquivo)
        registros["estacoes"].append("Kairós")
        registros["portais"].extend(
            [
                {
                    "id": "p16",
                    "estacao_1": "Jade",
                    "estacao_2": "Kairós",
                    "tempo": 6,
                    "energia": 9,
                    "risco": 4,
                },
                {
                    "id": "p17",
                    "estacao_1": "Kairós",
                    "estacao_2": "Aurora",
                    "tempo": 9,
                    "energia": 10,
                    "risco": 5,
                },
            ]
        )
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8") as arquivo:
            json.dump(registros, arquivo, ensure_ascii=False)
            arquivo.flush()
            mapa_kairos = carregar_mapa(arquivo.name)

        isoladas, caminho = simular_queda(mapa_kairos, "p10")
        self.assertEqual(isoladas, [])
        self.assertEqual(caminho, ["Jade", "Kairós", "Aurora"])
        saida = io.StringIO()
        with patch("builtins.input", side_effect=["6", "p10", "0"]):
            with redirect_stdout(saida):
                menu(mapa_kairos)
        self.assertIn(
            "Rota disponível: Jade > Kairós > Aurora | saltos: 2",
            saida.getvalue(),
        )

    def test_sem_p10_nao_ha_rota_de_jade_a_aurora(self):
        isoladas, caminho = simular_queda(self.mapa, "p10")
        self.assertEqual(
            set(isoladas), {"Gávea", "Hélice", "Íris", "Jade"}
        )
        self.assertEqual(caminho, [])

    def test_queda_de_p10_nao_modifica_o_mapa_permanentemente(self):
        isoladas, caminho = simular_queda(self.mapa, "p10")
        self.assertEqual(len(isoladas), 4)
        self.assertFalse(caminho)
        caminho_aberto, _ = rota_menos_saltos(self.mapa, "Jade", "Aurora")
        self.assertEqual(len(caminho_aberto) - 1, 6)

    def test_rede_minima_gera_mapa_destacado(self):
        with tempfile.TemporaryDirectory() as diretorio:
            arquivo = Path(diretorio) / "rede.svg"
            salvar_mapa_rede_minima(self.mapa, arquivo)
            svg = arquivo.read_text(encoding="utf-8")
        self.assertIn("p1 (3)", svg)
        self.assertIn("Total: 22 células de energia", svg)
        self.assertEqual(svg.count('stroke="#dc2626"'), 9)

    def test_menu_responde_a_consulta_surpresa_t4(self):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=["6", "p10", "0"]):
            with redirect_stdout(saida):
                menu(self.mapa)
        texto = saida.getvalue()
        self.assertIn("Resposta T4 — Jade até Aurora", texto)
        self.assertIn("Habitantes isolados: 48.000", texto)
        self.assertIn("Não existe rota de Jade até Aurora", texto)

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
