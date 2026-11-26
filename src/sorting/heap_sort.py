"""
Implementação manual do algoritmo Heap Sort.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional

from src.metrics.tracker import ContadorOperacoes, ResultadoOrdenacao
from src.sorting.base import AlgoritmoOrdenacao


class HeapSort(AlgoritmoOrdenacao):
    """
    Algoritmo de Ordenação por Heap (Heap Sort) com Heapify Iterativo.

    VANTAGEM TEÓRICA E ROBUSTEZ:
        Ao contrário do Quick Sort, o Heap Sort possui garantia matemática estrita
        de limite superior O(n log n) no pior caso, sem depender de aleatoriedade
        ou distribuição dos dados de entrada. Além disso, é totalmente in-place (O(1)
        de memória adicional), superando o Merge Sort em consumo de memória RAM.

    COMPLEXIDADE DE TEMPO:
        - Melhor Caso: O(n log n) - Construção do heap O(n) + n remoções de O(log n).
        - Caso Médio: O(n log n) - Desempenho altamente consistente e independente do estado inicial.
        - Pior Caso: O(n log n) - Garantido para qualquer permutação da entrada.

    COMPLEXIDADE DE ESPAÇO:
        - Espaço Auxiliar: O(1) - Opera rearranjando os nós diretamente dentro do próprio vetor.
        - Pilha de Execução: O(1) - Implementação do `heapify` é iterativa, sem chamadas recursivas.

    ESTABILIDADE:
        - Não Estável: Elementos são movidos pela árvore binária baseada em relações de parentesco
          (índices 2*i + 1 e 2*i + 2), o que pode alterar a ordem de chaves iguais.
    """

    def __init__(self):
        super().__init__(nome="Heap Sort")

    def ordenar(
        self,
        dados: List[Any],
        key: Callable[[Any], Any] = lambda x: x,
        reverse: bool = False,
        limite: Optional[int] = None
    ) -> ResultadoOrdenacao:
        """
        Executa a ordenação Heap Sort manual.

        Parâmetros:
            dados: Lista original de dados.
            key: Função que extrai a chave comparável do elemento.
            reverse: True para ordem decrescente, False para crescente.
            limite: Limite opcional de registros.
        """
        arr = self.preparar_amostra(dados, limite)
        n = len(arr)

        tracker = ContadorOperacoes(self.nome)
        tracker.iniciar_cronometro()

        if n <= 1:
            tracker.parar_cronometro()
            return tracker.finalizar(arr)

        # 1. Fase de Construção do Heap (Build Heap): O(n)
        # Começa do último nó interno não-folha (n // 2 - 1) até a raiz (0)
        for i in range(n // 2 - 1, -1, -1):
            self._heapify_iterativo(arr, n, i, key, reverse, tracker)

        # 2. Fase de Extração: O(n log n)
        # Extrai repetidamente o elemento da raiz para o final do vetor
        for i in range(n - 1, 0, -1):
            # Move a raiz atual (maior elemento na ordem) para o final
            tracker.trocar(arr, 0, i)

            # Restaura a propriedade do heap para o tamanho reduzido i
            self._heapify_iterativo(arr, i, 0, key, reverse, tracker)

        tracker.parar_cronometro()
        return tracker.finalizar(arr)

    def _heapify_iterativo(
        self,
        arr: List[Any],
        tamanho_heap: int,
        indice_raiz: int,
        key: Callable[[Any], Any],
        reverse: bool,
        tracker: ContadorOperacoes
    ) -> None:
        """
        Garante que a subárvore enraizada em indice_raiz satisfaça a propriedade de heap.
        Implementado de forma puramente iterativa para eliminar qualquer risco de
        RecursionError em árvores com grandes profundidades.
        """
        raiz_atual = indice_raiz

        while True:
            filho_esq = 2 * raiz_atual + 1
            filho_dir = 2 * raiz_atual + 2
            extremo = raiz_atual  # Maior nó (se crescente) ou Menor nó (se decrescente)

            # Verifica se o filho esquerdo deve substituir a raiz atual
            if filho_esq < tamanho_heap:
                chave_esq = key(arr[filho_esq])
                chave_extremo = key(arr[extremo])
                # Para ordem crescente (reverse=False): Heap Máximo (chave_esq > chave_extremo)
                # Para ordem decrescente (reverse=True): Heap Mínimo (chave_esq < chave_extremo)
                if tracker.comparar(chave_esq, chave_extremo, reverse=reverse):
                    extremo = filho_esq

            # Verifica se o filho direito deve substituir o extremo atual
            if filho_dir < tamanho_heap:
                chave_dir = key(arr[filho_dir])
                chave_extremo = key(arr[extremo])
                if tracker.comparar(chave_dir, chave_extremo, reverse=reverse):
                    extremo = filho_dir

            # Se a raiz atual já é o extremo correto, o heapify desta subárvore está concluído
            if extremo == raiz_atual:
                break

            # Caso contrário, desce o elemento e continua iterando no nó filho trocado
            tracker.trocar(arr, raiz_atual, extremo)
            raiz_atual = extremo
