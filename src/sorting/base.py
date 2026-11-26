"""
Módulo Base para Algoritmos de Ordenação.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable, List, Optional

from src.metrics.tracker import ContadorOperacoes, ResultadoOrdenacao


class AlgoritmoOrdenacao(ABC):
    """
    Classe base abstrata para todos os algoritmos de ordenação manuais.

    Garante:
    - Interface comum de execução: método `ordenar(...)`.
    - Imutabilidade da lista original recebida (criação defensiva de cópia).
    - Suporte a limitação de registros (amostras) para algoritmos O(n²).
    - Suporte a funções de chave customizadas (`key`) e ordenação decrescente (`reverse`).
    """

    def __init__(self, nome: str):
        self.nome = nome

    def preparar_amostra(
        self,
        dados: List[Any],
        limite: Optional[int] = None
    ) -> List[Any]:
        """
        Cria uma cópia rasa da lista original (ou de uma subamostra se limite for definido),
        assegurando que os dados originais do chamador nunca sejam modificados.

        Parâmetros:
            dados: Lista original de dados.
            limite: Quantidade máxima de registros a processar.

        Retorna:
            Nova lista contendo a amostra independente a ser ordenada.
        """
        if limite is not None and limite > 0:
            return list(dados[:limite])
        return list(dados)

    @abstractmethod
    def ordenar(
        self,
        dados: List[Any],
        key: Callable[[Any], Any] = lambda x: x,
        reverse: bool = False,
        limite: Optional[int] = None
    ) -> ResultadoOrdenacao:
        """
        Executa a ordenação manual sobre os dados fornecidos.

        Parâmetros:
            dados: Lista de elementos a serem ordenados.
            key: Função que extrai a chave de comparação de cada elemento.
            reverse: Se True, ordena em ordem decrescente; caso contrário, crescente.
            limite: Limite opcional de registros para proteger algoritmos O(n²).

        Retorna:
            ResultadoOrdenacao com a lista ordenada, contadores de operações e tempo.
        """
        pass
