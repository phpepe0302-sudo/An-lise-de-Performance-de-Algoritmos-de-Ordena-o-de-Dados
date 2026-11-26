"""
Implementação manual do algoritmo Merge Sort (Iterativo / Bottom-Up).

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional

from src.metrics.tracker import ContadorOperacoes, ResultadoOrdenacao
from src.sorting.base import AlgoritmoOrdenacao


class MergeSort(AlgoritmoOrdenacao):
    """
    Algoritmo de Ordenação por Intercalação (Merge Sort).

    ESTRATÉGIA ITERATIVA BOTTOM-UP (SEGURANÇA CONTRA ESTOURO DE RECURSÃO):
        Para garantir suporte a bases com centenas de milhares de linhas sem risco de
        'RecursionError' (limite de pilha do Python) e evitar o overhead de fatiamentos
        excessivos de listas (slices), esta implementação utiliza o modelo Bottom-Up
        (de baixo para cima):
        1. Inicia mesclando sublistas de tamanho 1 em sublistas de tamanho 2;
        2. Dobra a largura para 4, 8, 16... até cobrir o tamanho total N;
        3. Utiliza um único vetor auxiliar pré-alocado de tamanho N.

    COMPLEXIDADE DE TEMPO:
        - Melhor Caso: O(n log n) - A árvore de divisões sempre tem profundidade log₂(n),
          e cada nível realiza n comparações/intercalações.
        - Caso Médio: O(n log n) - Desempenho estritamente previsível e assintótico.
        - Pior Caso: O(n log n) - Não sofre degradação em dados ordenados ou invertidos.

    COMPLEXIDADE DE ESPAÇO:
        - Espaço Auxiliar: O(n) - Necessita de memória proporcional a N para o vetor
          de intercalação temporário.
        - Pilha de Execução: O(1) - Por ser iterativo, a profundidade de pilha é constante.

    ESTABILIDADE:
        - Estável: Ao intercalar elementos com chaves equivalentes, o elemento da sublista
          à esquerda sempre é selecionado primeiro, garantindo a ordem original.
    """

    def __init__(self):
        super().__init__(nome="Merge Sort")

    def ordenar(
        self,
        dados: List[Any],
        key: Callable[[Any], Any] = lambda x: x,
        reverse: bool = False,
        limite: Optional[int] = None
    ) -> ResultadoOrdenacao:
        """
        Executa a ordenação Merge Sort manual iterativa.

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

        # Buffer auxiliar pré-alocado uma única vez para evitar realocações dinâmicas
        aux: List[Any] = [None] * n

        largura = 1
        while largura < n:
            # Percorre o array em blocos de tamanho (2 * largura)
            for inicio in range(0, n, 2 * largura):
                meio = min(inicio + largura, n)
                fim = min(inicio + 2 * largura, n)

                # Intercala os subvetores arr[inicio:meio] e arr[meio:fim]
                self._intercalar(arr, aux, inicio, meio, fim, key, reverse, tracker)

            largura *= 2

        tracker.parar_cronometro()
        return tracker.finalizar(arr)

    def _intercalar(
        self,
        arr: List[Any],
        aux: List[Any],
        inicio: int,
        meio: int,
        fim: int,
        key: Callable[[Any], Any],
        reverse: bool,
        tracker: ContadorOperacoes
    ) -> None:
        """
        Intercala duas metades contíguas ordenadas: [inicio...meio-1] e [meio...fim-1].
        """
        i = inicio   # Ponteiro da metade esquerda
        j = meio     # Ponteiro da metade direita
        k = inicio   # Ponteiro de escrita no buffer auxiliar

        while i < meio and j < fim:
            chave_i = key(arr[i])
            chave_j = key(arr[j])

            # Verifica se chave_i deve vir antes ou é igual a chave_j (para manter estabilidade)
            if tracker.eh_menor_ou_igual(chave_i, chave_j, reverse=reverse):
                aux[k] = arr[i]
                tracker.registrar_atribuicao(1)
                i += 1
            else:
                aux[k] = arr[j]
                tracker.registrar_atribuicao(1)
                j += 1
            k += 1

        # Copia os elementos restantes da metade esquerda (se houver)
        while i < meio:
            aux[k] = arr[i]
            tracker.registrar_atribuicao(1)
            i += 1
            k += 1

        # Copia os elementos restantes da metade direita (se houver)
        while j < fim:
            aux[k] = arr[j]
            tracker.registrar_atribuicao(1)
            j += 1
            k += 1

        # Transfere os elementos ordenados do buffer auxiliar de volta para arr
        for idx in range(inicio, fim):
            arr[idx] = aux[idx]
            tracker.registrar_atribuicao(1)
