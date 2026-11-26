"""
Testes unitários para os algoritmos manuais de ordenação e rastreadores de métricas.
"""

from datetime import datetime
import unittest

from src.criteria.keys import chave_data_hora, chave_municipio
from src.sorting import (
    BubbleSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
)


class TestSortingAlgorithms(unittest.TestCase):
    """Validação da corretude de todos os algoritmos manuais."""

    def setUp(self):
        self.algoritmos = [
            BubbleSort(),
            InsertionSort(),
            MergeSort(),
            QuickSort(),
            HeapSort(),
        ]

    def test_lista_vazia(self):
        """Todos os algoritmos devem suportar lista vazia sem erro."""
        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome):
                res = algo.ordenar([])
                self.assertEqual(res.dados, [])
                self.assertEqual(res.tamanho_entrada, 0)
                self.assertEqual(res.comparacoes, 0)

    def test_lista_um_elemento(self):
        """Todos os algoritmos devem suportar lista unitária."""
        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome):
                res = algo.ordenar([42])
                self.assertEqual(res.dados, [42])
                self.assertEqual(res.tamanho_entrada, 1)

    def test_ordenacao_crescente_e_decrescente_numeros(self):
        """Verifica a ordenação padrão e reversa de números inteiros."""
        desordenada = [64, 25, 12, 22, 11, 90, 22]
        esperada_crescente = [11, 12, 22, 22, 25, 64, 90]
        esperada_decrescente = [90, 64, 25, 22, 22, 12, 11]

        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome, ordem="crescente"):
                res_cresc = algo.ordenar(desordenada, reverse=False)
                self.assertEqual(res_cresc.dados, esperada_crescente)
                self.assertGreater(res_cresc.comparacoes, 0)

            with self.subTest(algoritmo=algo.nome, ordem="decrescente"):
                res_decresc = algo.ordenar(desordenada, reverse=True)
                self.assertEqual(res_decresc.dados, esperada_decrescente)
                self.assertGreater(res_decresc.comparacoes, 0)

    def test_imutabilidade_lista_original(self):
        """Garante que a lista original fornecida pelo usuário NUNCA seja modificada."""
        original = [5, 3, 1, 4, 2]
        copia_controle = list(original)

        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome):
                algo.ordenar(original)
                self.assertEqual(
                    original,
                    copia_controle,
                    f"{algo.nome} mutou a lista original!"
                )

    def test_limite_amostra(self):
        """Verifica se o parâmetro 'limite' fatiou corretamente a entrada."""
        dados = list(range(100, 0, -1))  # 100 elementos invertidos
        limite = 15

        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome):
                res = algo.ordenar(dados, limite=limite)
                self.assertEqual(res.tamanho_entrada, limite)
                self.assertEqual(len(res.dados), limite)
                # Verifica se a amostra fatiada ficou ordenada
                self.assertEqual(res.dados, sorted(dados[:limite]))

    def test_ordenacao_dados_queimadas_por_municipio(self):
        """Testa ordenação com chave de município em dicionários."""
        registros = [
            {"municipio": "SANTA MARIA", "id": 1},
            {"municipio": "BAGÉ", "id": 2},
            {"municipio": "PORTO ALEGRE", "id": 3},
            {"municipio": "CAXIAS DO SUL", "id": 4},
        ]
        ordem_esperada = ["BAGÉ", "CAXIAS DO SUL", "PORTO ALEGRE", "SANTA MARIA"]

        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome):
                res = algo.ordenar(registros, key=chave_municipio)
                nomes_ordenados = [r["municipio"] for r in res.dados]
                self.assertEqual(nomes_ordenados, ordem_esperada)

    def test_ordenacao_dados_queimadas_por_data(self):
        """Testa ordenação cronológica com datetime."""
        registros = [
            {"data_hora": datetime(2024, 5, 10, 18, 0), "id": "A"},
            {"data_hora": datetime(2023, 1, 15, 10, 30), "id": "B"},
            {"data_hora": datetime(2023, 12, 31, 23, 59), "id": "C"},
        ]
        ids_esperados = ["B", "C", "A"]

        for algo in self.algoritmos:
            with self.subTest(algoritmo=algo.nome):
                res = algo.ordenar(registros, key=chave_data_hora)
                ids_ordenados = [r["id"] for r in res.dados]
                self.assertEqual(ids_ordenados, ids_esperados)

    def test_resistencia_a_pior_caso_e_sem_recursion_error(self):
        """
        Garante que MergeSort, QuickSort e HeapSort consigam ordenar 2.000 elementos
        já ordenados e invertidos sem erro de recursão (RecursionError).
        """
        dados_ordenados = list(range(2000))
        dados_invertidos = list(range(1999, -1, -1))

        for algo in [MergeSort(), QuickSort(), HeapSort()]:
            with self.subTest(algoritmo=algo.nome):
                res1 = algo.ordenar(dados_ordenados)
                self.assertEqual(res1.dados, dados_ordenados)

                res2 = algo.ordenar(dados_invertidos)
                self.assertEqual(res2.dados, dados_ordenados)


if __name__ == "__main__":
    unittest.main()
