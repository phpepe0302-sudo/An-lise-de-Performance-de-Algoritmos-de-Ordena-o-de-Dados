"""
Suíte de testes unitários para o módulo de carregamento e tratamento de dados (data_loader).
"""

import tempfile
from datetime import datetime
from pathlib import Path
import unittest

from src.data_loader.loader import (
    carregar_arquivo_csv,
    carregar_dados_queimadas,
    gerar_resumo_base,
    identificar_colunas,
    limpar_texto,
    DataFileNotFoundError,
    EmptyDataError,
    MissingColumnError,
)


class TestDataLoader(unittest.TestCase):
    """Testes unitários para validação das regras de negócio do carregador de dados."""

    def setUp(self):
        """Cria um diretório temporário para arquivos de teste."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        """Limpa os arquivos temporários criados nos testes."""
        self.temp_dir.cleanup()

    def test_limpar_texto(self):
        """Verifica a remoção de espaços extras mantendo acentos corretos."""
        self.assertEqual(limpar_texto("  PORTO   ALEGRE  "), "PORTO ALEGRE")
        self.assertEqual(limpar_texto("  BAGÉ  "), "BAGÉ")
        self.assertEqual(limpar_texto("CANGUÇU\t"), "CANGUÇU")
        self.assertEqual(limpar_texto(None), "")

    def test_identificar_colunas_valido(self):
        """Verifica identificação correta com variações de nomes nas colunas."""
        cabecalho = ["id_bdq", "data_pas", "municipio", "bioma", "lat", "lon"]
        mapa = identificar_colunas(cabecalho)
        self.assertEqual(mapa["data_hora"], "data_pas")
        self.assertEqual(mapa["municipio"], "municipio")
        self.assertEqual(mapa["bioma"], "bioma")

    def test_identificar_colunas_com_data_hora_gmt(self):
        """Verifica identificação com outro padrão comum do INPE (data_hora_gmt)."""
        cabecalho = ["data_hora_gmt", "nm_municipio", "nm_bioma"]
        mapa = identificar_colunas(cabecalho)
        self.assertEqual(mapa["data_hora"], "data_hora_gmt")
        self.assertEqual(mapa["municipio"], "nm_municipio")
        self.assertEqual(mapa["bioma"], "nm_bioma")

    def test_identificar_colunas_ausente(self):
        """Deve lançar MissingColumnError quando uma coluna obrigatória estiver ausente."""
        cabecalho_incompleto = ["data_pas", "municipio"]  # falta bioma
        with self.assertRaises(MissingColumnError) as ctx:
            identificar_colunas(cabecalho_incompleto, "teste.csv")
        self.assertIn("bioma", str(ctx.exception))

    def test_arquivo_inexistente(self):
        """Deve lançar DataFileNotFoundError se o arquivo não existir."""
        caminho_inexistente = self.temp_path / "arquivo_fantasma.csv"
        with self.assertRaises(DataFileNotFoundError):
            carregar_arquivo_csv(caminho_inexistente)

    def test_arquivo_vazio(self):
        """Deve lançar EmptyDataError se o arquivo tiver 0 bytes."""
        arquivo_vazio = self.temp_path / "vazio.csv"
        arquivo_vazio.touch()
        with self.assertRaises(EmptyDataError):
            carregar_arquivo_csv(arquivo_vazio)

    def test_arquivo_apenas_cabecalho(self):
        """Deve lançar EmptyDataError se o arquivo só tiver o cabeçalho."""
        arquivo_so_cabecalho = self.temp_path / "so_cabecalho.csv"
        arquivo_so_cabecalho.write_text("data_pas,municipio,bioma\n", encoding="utf-8")
        with self.assertRaises(EmptyDataError):
            carregar_arquivo_csv(arquivo_so_cabecalho)

    def test_leitura_e_tratamento_sucesso(self):
        """Testa o pipeline completo de leitura, conversão de data e limpeza de texto."""
        conteudo_csv = (
            "data_pas,municipio,bioma,lat,lon\n"
            "2023-05-10 14:30:00,  SANTA   MARIA  ,  Pampa  ,-29.68,-53.80\n"
            "2023-05-11 10:15:00,BAGÉ,Pampa,-31.33,-54.10\n"
            "data_invalida,CAXIAS DO SUL,Mata Atlântica,-29.16,-51.17\n"  # data inválida deve ser descartada
            "2023-05-12 18:00:00,,Mata Atlântica,-29.00,-51.00\n"        # município vazio descartado
        )
        csv_file = self.temp_path / "teste_dados.csv"
        csv_file.write_text(conteudo_csv, encoding="utf-8")

        registros = carregar_arquivo_csv(csv_file)
        self.assertEqual(len(registros), 2)

        reg1 = registros[0]
        self.assertIsInstance(reg1["data_hora"], datetime)
        self.assertEqual(reg1["data_hora"], datetime(2023, 5, 10, 14, 30, 0))
        self.assertEqual(reg1["municipio"], "SANTA MARIA")
        self.assertEqual(reg1["bioma"], "Pampa")
        self.assertAlmostEqual(reg1["lat"], -29.68)
        self.assertAlmostEqual(reg1["lon"], -53.80)

        reg2 = registros[1]
        self.assertEqual(reg2["municipio"], "BAGÉ")

    def test_unificacao_multiplos_arquivos(self):
        """Testa a junção de múltiplos arquivos CSV (simulando 2023 e 2024)."""
        csv_2023 = self.temp_path / "focos_2023.csv"
        csv_2023.write_text(
            "data_pas,municipio,bioma\n"
            "2023-01-01 12:00:00,PELOTAS,Pampa\n",
            encoding="utf-8"
        )

        csv_2024 = self.temp_path / "focos_2024.csv"
        csv_2024.write_text(
            "data_hora_gmt,cidade,bioma\n"
            "2024-02-01 15:30:00,PORTO ALEGRE,Mata Atlântica\n",
            encoding="utf-8"
        )

        base_unificada = carregar_dados_queimadas([csv_2023, csv_2024])
        self.assertEqual(len(base_unificada), 2)
        self.assertEqual(base_unificada[0]["municipio"], "PELOTAS")
        self.assertEqual(base_unificada[1]["municipio"], "PORTO ALEGRE")

    def test_gerar_resumo_base(self):
        """Testa o cálculo correto das métricas do resumo da base."""
        dados = [
            {"data_hora": datetime(2023, 1, 10, 12, 0), "municipio": "BAGÉ", "bioma": "Pampa"},
            {"data_hora": datetime(2023, 6, 20, 14, 0), "municipio": "BAGÉ", "bioma": "Pampa"},
            {"data_hora": datetime(2024, 3, 15, 16, 0), "municipio": "PELOTAS", "bioma": "Pampa"},
            {"data_hora": datetime(2024, 7, 5, 18, 0), "municipio": "TORRES", "bioma": "Mata Atlântica"},
        ]
        resumo = gerar_resumo_base(dados)
        self.assertEqual(resumo["total_registros"], 4)
        self.assertEqual(resumo["periodo_inicio"], datetime(2023, 1, 10, 12, 0))
        self.assertEqual(resumo["periodo_fim"], datetime(2024, 7, 5, 18, 0))
        self.assertEqual(resumo["qtd_municipios_distintos"], 3)
        self.assertEqual(resumo["qtd_biomas_distintos"], 2)
        self.assertEqual(resumo["contagem_por_ano"][2023], 2)
        self.assertEqual(resumo["contagem_por_ano"][2024], 2)
        self.assertEqual(resumo["top_municipios"][0], ("BAGÉ", 2))


if __name__ == "__main__":
    unittest.main()
