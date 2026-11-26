"""
Módulo de Rastreamento de Operações e Métricas de Desempenho.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.

Responsabilidade:
- Encapsular os contadores de comparações, trocas, movimentações e atribuições.
- Medir com precisão em nanossegundos/microssegundos o tempo de execução (time.perf_counter).
- Estruturar o objeto de resultado imutável (ResultadoOrdenacao).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable, List, Optional


@dataclass(frozen=True)
class ResultadoOrdenacao:
    """
    Objeto imutável contendo o resultado da ordenação e as métricas coletadas.

    Atributos:
        dados: Lista resultante ordenada.
        algoritmo: Nome identificador do algoritmo utilizado.
        tamanho_entrada: Quantidade de registros ordenados (N).
        comparacoes: Número total de comparações entre chaves efetuadas.
        trocas: Número de trocas de posição entre elementos (swaps).
        atribuicoes: Número de atribuições/deslocamentos em posições de lista.
        tempo_execucao_s: Tempo de execução em segundos (ponto flutuante).
        tempo_execucao_ms: Tempo de execução em milissegundos.
    """
    dados: List[Any]
    algoritmo: str
    tamanho_entrada: int
    comparacoes: int
    trocas: int
    atribuicoes: int
    tempo_execucao_s: float
    tempo_execucao_ms: float

    def __repr__(self) -> str:
        return (
            f"<ResultadoOrdenacao algoritmo='{self.algoritmo}' "
            f"N={self.tamanho_entrada:,} "
            f"tempo={self.tempo_execucao_ms:.3f}ms "
            f"comparacoes={self.comparacoes:,} "
            f"trocas={self.trocas:,} "
            f"atribuicoes={self.atribuicoes:,}>"
        )

    def formatar_relatorio(self) -> str:
        """Gera um relatório textual formatado das métricas deste resultado."""
        largura = 50
        linhas = [
            "-" * largura,
            f" Relatório: {self.algoritmo} ".center(largura, "="),
            "-" * largura,
            f" • Registros (N)    : {self.tamanho_entrada:,}".replace(",", "."),
            f" • Tempo            : {self.tempo_execucao_ms:.4f} ms ({self.tempo_execucao_s:.6f} s)",
            f" • Comparações      : {self.comparacoes:,}".replace(",", "."),
            f" • Trocas (swaps)   : {self.trocas:,}".replace(",", "."),
            f" • Atribuições      : {self.atribuicoes:,}".replace(",", "."),
            "-" * largura,
        ]
        return "\n".join(linhas)


class ContadorOperacoes:
    """
    Controlador de instrumentação que audita cada operação relevante
    executada por um algoritmo de ordenação.
    """

    def __init__(self, nome_algoritmo: str = "Algoritmo"):
        self.nome_algoritmo = nome_algoritmo
        self.comparacoes: int = 0
        self.trocas: int = 0
        self.atribuicoes: int = 0
        self._inicio_tempo: float = 0.0
        self._fim_tempo: float = 0.0

    def iniciar_cronometro(self) -> None:
        """Inicia a contagem de tempo de alta resolução."""
        self._inicio_tempo = time.perf_counter()

    def parar_cronometro(self) -> None:
        """Encerra a contagem de tempo."""
        self._fim_tempo = time.perf_counter()

    def tempo_total_segundos(self) -> float:
        """Retorna a duração total em segundos."""
        return max(0.0, self._fim_tempo - self._inicio_tempo)

    def tempo_total_ms(self) -> float:
        """Retorna a duração total em milissegundos."""
        return self.tempo_total_segundos() * 1000.0

    # -----------------------------------------------------------------
    # Métodos de Auditoria de Comparações
    # -----------------------------------------------------------------

    def comparar(self, chave_a: Any, chave_b: Any, reverse: bool = False) -> bool:
        """
        Compara duas chaves e incrementa o contador de comparações.

        Se reverse=False (ordem crescente):
            Retorna True se chave_a > chave_b (indica que a deve vir depois de b).
        Se reverse=True (ordem decrescente):
            Retorna True se chave_a < chave_b (indica que a deve vir depois de b).
        """
        self.comparacoes += 1
        if reverse:
            return chave_a < chave_b
        return chave_a > chave_b

    def eh_menor(self, chave_a: Any, chave_b: Any, reverse: bool = False) -> bool:
        """
        Compara se chave_a deve preceder chave_b segundo a ordem desejada.
        Incrementa o contador de comparações.
        """
        self.comparacoes += 1
        if reverse:
            return chave_a > chave_b
        return chave_a < chave_b

    def eh_menor_ou_igual(self, chave_a: Any, chave_b: Any, reverse: bool = False) -> bool:
        """
        Compara se chave_a <= chave_b (ou >= se reverse), incrementando comparações.
        Essencial para algoritmos estáveis como Merge Sort.
        """
        self.comparacoes += 1
        if reverse:
            return chave_a >= chave_b
        return chave_a <= chave_b

    # -----------------------------------------------------------------
    # Métodos de Auditoria de Movimentações / Trocas
    # -----------------------------------------------------------------

    def trocar(self, lista: List[Any], i: int, j: int) -> None:
        """
        Troca dois elementos de posição em uma lista:
        lista[i], lista[j] = lista[j], lista[i]

        Incrementa 1 troca e 2 atribuições.
        """
        lista[i], lista[j] = lista[j], lista[i]
        self.trocas += 1
        self.atribuicoes += 2

    def atribuir(self, lista: List[Any], indice: int, valor: Any) -> None:
        """
        Atribui um valor em um índice da lista: lista[indice] = valor.
        Incrementa o contador de atribuições.
        """
        lista[indice] = valor
        self.atribuicoes += 1

    def registrar_atribuicao(self, quantidade: int = 1) -> None:
        """Registra manualmente atribuições em variáveis auxiliares."""
        self.atribuicoes += quantidade

    # -----------------------------------------------------------------
    # Construção do Resultado
    # -----------------------------------------------------------------

    def finalizar(self, lista_ordenada: List[Any]) -> ResultadoOrdenacao:
        """
        Finaliza a medição de tempo e constrói o objeto ResultadoOrdenacao.
        """
        tempo_s = self.tempo_total_segundos()
        tempo_ms = self.tempo_total_ms()

        return ResultadoOrdenacao(
            dados=lista_ordenada,
            algoritmo=self.nome_algoritmo,
            tamanho_entrada=len(lista_ordenada),
            comparacoes=self.comparacoes,
            trocas=self.trocas,
            atribuicoes=self.atribuicoes,
            tempo_execucao_s=tempo_s,
            tempo_execucao_ms=tempo_ms,
        )
