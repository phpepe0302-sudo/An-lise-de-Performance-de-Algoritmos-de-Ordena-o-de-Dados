"""
Implementação manual do algoritmo Bubble Sort.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional

from src.metrics.tracker import ContadorOperacoes, ResultadoOrdenacao
from src.sorting.base import AlgoritmoOrdenacao


class BubbleSort(AlgoritmoOrdenacao):
    """
    Algoritmo de Ordenação por Bolha (Bubble Sort) com otimização de parada antecipada.

    COMPLEXIDADE DE TEMPO:
        - Melhor Caso: O(n) - Ocorre quando a lista já está ordenada (detectado pela flag 'houve_troca').
        - Caso Médio: O(n²) - Comparações e trocas frequentes entre pares adjacentes.
        - Pior Caso: O(n²) - Ocorre quando a lista está em ordem estritamente invertida.

    COMPLEXIDADE DE ESPAÇO:
        - Espaço Auxiliar: O(1) - Algoritmo puramente in-place, opera sobre a cópia sem memória adicional.

    ESTABILIDADE:
        - Estável: Preserva a ordem relativa de elementos com chaves iguais.
    """

    def __init__(self):
        super().__init__(nome="Bubble Sort")

    def ordenar(
        self,
        dados: List[Any],
        key: Callable[[Any], Any] = lambda x: x,
        reverse: bool = False,
        limite: Optional[int] = None
    ) -> ResultadoOrdenacao:
        """
        Executa a ordenação Bubble Sort manual.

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

        for i in range(n - 1):
            houve_troca = False
            limite_interno = n - 1 - i

            for j in range(limite_interno):
                chave_atual = key(arr[j])
                chave_proximo = key(arr[j + 1])

                # Se chave_atual deve vir depois de chave_proximo segundo a ordenação desejada:
                if tracker.comparar(chave_atual, chave_proximo, reverse=reverse):
                    tracker.trocar(arr, j, j + 1)
                    houve_troca = True

            # Otimização: se nenhuma troca ocorreu nesta passagem, a lista já está ordenada
            if not houve_troca:
                break

        tracker.parar_cronometro()
        return tracker.finalizar(arr)
