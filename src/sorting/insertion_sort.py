"""
Implementação manual do algoritmo Insertion Sort.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional

from src.metrics.tracker import ContadorOperacoes, ResultadoOrdenacao
from src.sorting.base import AlgoritmoOrdenacao


class InsertionSort(AlgoritmoOrdenacao):
    """
    Algoritmo de Ordenação por Inserção (Insertion Sort).

    COMPLEXIDADE DE TEMPO:
        - Melhor Caso: O(n) - Quando a lista já está ordenada; realiza apenas (n - 1) comparações
          e zero deslocamentos de elementos.
        - Caso Médio: O(n²) - Em listas aleatórias, cada elemento percorre em média metade
          dos elementos anteriores.
        - Pior Caso: O(n²) - Quando a lista está em ordem estritamente invertida, exigindo
          o número máximo de comparações e movimentações (~ n²/2).

    COMPLEXIDADE DE ESPAÇO:
        - Espaço Auxiliar: O(1) - Opera in-place sobre a cópia, necessitando apenas de uma
          variável temporária para armazenar o elemento inserido.

    ESTABILIDADE:
        - Estável: Não altera a posição relativa de elementos com chaves equivalentes.
    """

    def __init__(self):
        super().__init__(nome="Insertion Sort")

    def ordenar(
        self,
        dados: List[Any],
        key: Callable[[Any], Any] = lambda x: x,
        reverse: bool = False,
        limite: Optional[int] = None
    ) -> ResultadoOrdenacao:
        """
        Executa a ordenação Insertion Sort manual.

        Parâmetros:
            dados: Lista original de dados.
            key: Função que extrai a chave comparável do elemento.
            reverse: True para ordem decrescente, False para crescente.
            limite: Limite de registros para evitar travamento em listas muito grandes.
        """
        arr = self.preparar_amostra(dados, limite)
        n = len(arr)

        tracker = ContadorOperacoes(self.nome)
        tracker.iniciar_cronometro()

        if n <= 1:
            tracker.parar_cronometro()
            return tracker.finalizar(arr)

        for i in range(1, n):
            elemento_atual = arr[i]
            chave_atual = key(elemento_atual)
            tracker.registrar_atribuicao(1)  # Atribuição da variável pivô/atual

            j = i - 1

            # Desloca os elementos que são maiores (ou menores se reverse) que a chave_atual
            while j >= 0:
                chave_anterior = key(arr[j])

                # Se arr[j] deve vir depois de elemento_atual:
                if tracker.comparar(chave_anterior, chave_atual, reverse=reverse):
                    tracker.atribuir(arr, j + 1, arr[j])
                    j -= 1
                else:
                    break

            # Insere o elemento atual em sua posição correta na sublista ordenada
            tracker.atribuir(arr, j + 1, elemento_atual)

        tracker.parar_cronometro()
        return tracker.finalizar(arr)
