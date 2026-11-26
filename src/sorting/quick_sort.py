"""
Implementação manual do algoritmo Quick Sort (Iterativo com Mediana de Três).

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

from src.metrics.tracker import ContadorOperacoes, ResultadoOrdenacao
from src.sorting.base import AlgoritmoOrdenacao


class QuickSort(AlgoritmoOrdenacao):
    """
    Algoritmo de Ordenação Rápida (Quick Sort) com Mediana de Três e Pilha Explícita.

    SEGURANÇA CONTRA ESTOURO DE RECURSÃO (RECURSION ERROR):
        O Quick Sort recursivo tradicional corre sério risco de estourar a pilha de
        chamadas do interpretador Python (limite padrão de 1.000 chamadas recursivas)
        ao lidar com conjuntos de dados com centenas de milhares de linhas, especialmente
        quando os dados estão quase ordenados ou invertidos.

        Para mitigar 100% esse risco, esta implementação utiliza:
        1. ESTRUTURA ITERATIVA COM PILHA EXPLÍCITA: Substitui a pilha de recursão
           do sistema operacional por uma lista Python de tuplas `(inicio, fim)`.
           Isso elimina o overhead de chamadas de função e impede estouro de pilha.
        2. ESTRATÉGIA MEDIANA DE TRÊS: Seleciona o pivô a partir da mediana entre
           o primeiro, o meio e o último elemento do intervalo. Isso neutraliza
           o pior caso em listas previamente ordenadas ou inversamente ordenadas.
        3. PARTICIONAMENTO DE HOARE: Mais eficiente que o de Lomuto, pois realiza
           em média três vezes menos trocas de elementos na memória.

    COMPLEXIDADE DE TEMPO:
        - Melhor Caso: O(n log n) - Quando o particionamento divide a lista sempre
          em metades equilibradas.
        - Caso Médio: O(n log n) - Comportamento padrão em entradas realistas e aleatórias.
        - Pior Caso: O(n²) - Ocorre teoricamente se todas as escolhas de pivô gerarem
          subpartições de tamanho 1 e (n - 1). A mediana de 3 reduz drasticamente essa chance.

    COMPLEXIDADE DE ESPAÇO:
        - Espaço Auxiliar: O(log n) - Tamanho máximo da pilha de intervalos empilhados,
          pois processa sempre o menor intervalo prioritariamente.
        - Pilha de Execução de Funções: O(1) - Iterativo, livre de recursão.

    ESTABILIDADE:
        - Não Estável: Trocas de elementos a longa distância podem alterar a ordem
          relativa de elementos com chaves iguais.
    """

    def __init__(self):
        super().__init__(nome="Quick Sort")

    def ordenar(
        self,
        dados: List[Any],
        key: Callable[[Any], Any] = lambda x: x,
        reverse: bool = False,
        limite: Optional[int] = None
    ) -> ResultadoOrdenacao:
        """
        Executa a ordenação Quick Sort manual iterativa.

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

        # Pilha explícita de intervalos a processar: guarda tuplas (inicio, fim)
        pilha: List[Tuple[int, int]] = [(0, n - 1)]

        while pilha:
            inicio, fim = pilha.pop()

            if inicio >= fim:
                continue

            # Escolha de pivô pela técnica da Mediana de Três
            self._mediana_de_tres(arr, inicio, fim, key, reverse, tracker)

            # Particionamento de Hoare
            indice_particao = self._particionar_hoare(arr, inicio, fim, key, reverse, tracker)

            # Para minimizar o tamanho da pilha de intervalos, empilhamos primeiro
            # a partição maior e processamos a menor primeiro (tamanho pilha limitado a O(log n))
            tam_esq = indice_particao - inicio + 1
            tam_dir = fim - indice_particao

            if tam_esq > tam_dir:
                pilha.append((inicio, indice_particao))
                pilha.append((indice_particao + 1, fim))
            else:
                pilha.append((indice_particao + 1, fim))
                pilha.append((inicio, indice_particao))

        tracker.parar_cronometro()
        return tracker.finalizar(arr)

    def _mediana_de_tres(
        self,
        arr: List[Any],
        inicio: int,
        fim: int,
        key: Callable[[Any], Any],
        reverse: bool,
        tracker: ContadorOperacoes
    ) -> None:
        """
        Ordena os elementos nas posições [inicio], [meio] e [fim],
        colocando a mediana na posição do meio para servir de pivô estável.
        """
        meio = (inicio + fim) // 2

        # Compara e ordena [inicio] e [meio]
        if tracker.comparar(key(arr[inicio]), key(arr[meio]), reverse=reverse):
            tracker.trocar(arr, inicio, meio)

        # Compara e ordena [inicio] e [fim]
        if tracker.comparar(key(arr[inicio]), key(arr[fim]), reverse=reverse):
            tracker.trocar(arr, inicio, fim)

        # Compara e ordena [meio] e [fim]
        if tracker.comparar(key(arr[meio]), key(arr[fim]), reverse=reverse):
            tracker.trocar(arr, meio, fim)

    def _particionar_hoare(
        self,
        arr: List[Any],
        inicio: int,
        fim: int,
        key: Callable[[Any], Any],
        reverse: bool,
        tracker: ContadorOperacoes
    ) -> int:
        """
        Aplica o esquema de particionamento de Hoare.
        Retorna o índice 'j' que delimita as partições arr[inicio...j] e arr[j+1...fim].
        """
        # O pivô é a chave do elemento do meio (já colocado como mediana)
        meio = (inicio + fim) // 2
        chave_pivo = key(arr[meio])
        tracker.registrar_atribuicao(1)

        i = inicio - 1
        j = fim + 1

        while True:
            # Avança o ponteiro i enquanto o elemento à esquerda deve vir antes do pivô
            while True:
                i += 1
                chave_i = key(arr[i])
                if not tracker.eh_menor(chave_i, chave_pivo, reverse=reverse):
                    break

            # Recua o ponteiro j enquanto o elemento à direita deve vir depois do pivô
            while True:
                j -= 1
                chave_j = key(arr[j])
                if not tracker.comparar(chave_j, chave_pivo, reverse=reverse):
                    break

            # Se os ponteiros se cruzaram, a partição está completa
            if i >= j:
                return j

            # Troca os elementos fora de ordem
            tracker.trocar(arr, i, j)
