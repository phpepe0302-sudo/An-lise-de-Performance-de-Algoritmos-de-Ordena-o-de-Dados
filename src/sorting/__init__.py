"""
Pacote de Algoritmos de Ordenação Manuais.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from .base import AlgoritmoOrdenacao
from .bubble_sort import BubbleSort
from .insertion_sort import InsertionSort
from .merge_sort import MergeSort
from .quick_sort import QuickSort
from .heap_sort import HeapSort

ALGORITMOS_DISPONIVEIS = {
    "bubble_sort": BubbleSort,
    "insertion_sort": InsertionSort,
    "merge_sort": MergeSort,
    "quick_sort": QuickSort,
    "heap_sort": HeapSort,
}

__all__ = [
    "AlgoritmoOrdenacao",
    "BubbleSort",
    "InsertionSort",
    "MergeSort",
    "QuickSort",
    "HeapSort",
    "ALGORITMOS_DISPONIVEIS",
]
