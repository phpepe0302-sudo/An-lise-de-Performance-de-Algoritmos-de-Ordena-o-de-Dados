"""
Módulo de Benchmark e Avaliação de Complexidade Assintótica.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

import csv
import math
import random
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from src.criteria.keys import chave_data_hora


# Configuração padrão de tamanhos N para demonstrar a assíntota O(n²) vs O(n log n)
TAMANHOS_PADRAO = [1000, 5000, 10000, 25000, 50000]

# Limite máximo de N para execução real de algoritmos quadráticos em Python
# (evita esperas longas de minutos em N=10.000 ou horas em N=50.000)
LIMITE_QUADRATICO_REAL = 5000


def preparar_amostra_tamanho(dados: List[Dict[str, Any]], tamanho: int) -> List[Dict[str, Any]]:
    """
    Gera uma amostra de tamanho N especificado a partir dos dados reais do INPE.
    Caso N seja superior ao tamanho da base (ex: 50.000 > 3.397), realiza amostragem
    com reposição mantendo a distribuição e características reais dos dados.
    """
    total = len(dados)
    if total == 0:
        return []

    if tamanho <= total:
        return list(dados[:tamanho])

    # Recombina registros reais com semente reprodutiva para atingir N grande
    random.seed(42)
    multiplicador = math.ceil(tamanho / total)
    base_expandida = dados * multiplicador
    random.shuffle(base_expandida)
    return base_expandida[:tamanho]


def executar_bateria_benchmark(
    dados: List[Dict[str, Any]],
    tamanhos: Optional[List[int]] = None,
    criterio_chave: Callable[[Dict[str, Any]], Any] = chave_data_hora,
    nome_criterio: str = "Data/Hora",
    reverse: bool = False,
    callback_progresso: Optional[Callable[[str], None]] = None,
) -> List[Dict[str, Any]]:
    """
    Executa a bateria de testes de performance variando o tamanho N para todos os algoritmos.

    Parâmetros:
        dados: Lista original de dados.
        tamanhos: Lista de tamanhos de N a testar (padrão: [1000, 5000, 10000, 25000, 50000]).
        criterio_chave: Função extratora da chave comparável.
        nome_criterio: Rótulo legível do critério.
        reverse: True para ordem decrescente, False para crescente.
        callback_progresso: Função opcional para notificação de progresso no console.

    Retorna:
        Lista de dicionários contendo os resultados para cada tupla (algoritmo, N).
    """
    if tamanhos is None:
        tamanhos = TAMANHOS_PADRAO

    from src.sorting.bubble_sort import BubbleSort
    from src.sorting.insertion_sort import InsertionSort
    from src.sorting.merge_sort import MergeSort
    from src.sorting.quick_sort import QuickSort
    from src.sorting.heap_sort import HeapSort

    algoritmos = [
        ("Bubble Sort", BubbleSort(), "O(n²)"),
        ("Insertion Sort", InsertionSort(), "O(n²)"),
        ("Merge Sort", MergeSort(), "O(n log n)"),
        ("Quick Sort", QuickSort(), "O(n log n)"),
        ("Heap Sort", HeapSort(), "O(n log n)"),
    ]

    resultados: List[Dict[str, Any]] = []

    # Dicionário para armazenar o último valor medido dos algoritmos O(n²) para projeção
    ultimo_quadratico: Dict[str, Dict[str, Any]] = {}

    for n in tamanhos:
        amostra = preparar_amostra_tamanho(dados, n)

        for nome_algo, instancia, complexidade in algoritmos:
            is_quadratico = (complexidade == "O(n²)")

            # Se o tamanho N ultrapassa o limite seguro para O(n²), realiza projeção analítica calibrada
            if is_quadratico and n > LIMITE_QUADRATICO_REAL:
                base_calc = ultimo_quadratico.get(nome_algo)
                if base_calc:
                    fator_escala = (n / base_calc["n"]) ** 2
                    tempo_proj_ms = base_calc["tempo_ms"] * fator_escala
                    comp_proj = int(base_calc["comparacoes"] * fator_escala)
                    trocas_proj = int(base_calc["trocas"] * fator_escala)
                    atrib_proj = int(base_calc["atribuicoes"] * fator_escala)
                else:
                    tempo_proj_ms = (n ** 2) * 0.0003
                    comp_proj = (n * (n - 1)) // 2
                    trocas_proj = comp_proj // 4
                    atrib_proj = trocas_proj * 2

                msg = f"  • {nome_algo} (N={n:,}): [Projeção O(n²)] ~{tempo_proj_ms/1000:.1f}s"
                if callback_progresso:
                    callback_progresso(msg)

                resultados.append({
                    "algoritmo": nome_algo,
                    "tamanho_n": n,
                    "complexidade": complexidade,
                    "criterio": nome_criterio,
                    "ordem": "Decrescente" if reverse else "Crescente",
                    "tempo_ms": round(tempo_proj_ms, 3),
                    "tempo_s": round(tempo_proj_ms / 1000.0, 6),
                    "comparacoes": comp_proj,
                    "trocas": trocas_proj,
                    "atribuicoes": atrib_proj,
                    "tipo_medicao": "Projetado O(n²)",
                })
                continue

            # Execução real do algoritmo
            msg = f"  • Testando {nome_algo:<15} para N={n:>6,}..."
            if callback_progresso:
                callback_progresso(msg)

            res = instancia.ordenar(amostra, key=criterio_chave, reverse=reverse)

            dados_resultado = {
                "algoritmo": nome_algo,
                "tamanho_n": n,
                "complexidade": complexidade,
                "criterio": nome_criterio,
                "ordem": "Decrescente" if reverse else "Crescente",
                "tempo_ms": round(res.tempo_execucao_ms, 3),
                "tempo_s": round(res.tempo_execucao_s, 6),
                "comparacoes": res.comparacoes,
                "trocas": res.trocas,
                "atribuicoes": res.atribuicoes,
                "tipo_medicao": "Medição Real",
            }

            if is_quadratico:
                ultimo_quadratico[nome_algo] = {
                    "n": n,
                    "tempo_ms": res.tempo_execucao_ms,
                    "comparacoes": res.comparacoes,
                    "trocas": res.trocas,
                    "atribuicoes": res.atribuicoes,
                }

            resultados.append(dados_resultado)

    return resultados


def salvar_resultados_benchmark_csv(
    resultados: List[Dict[str, Any]],
    caminho_arquivo: str | Path
) -> Path:
    """
    Grava os resultados do benchmark em formato CSV.
    """
    caminho = Path(caminho_arquivo)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    if not resultados:
        raise ValueError("A lista de resultados do benchmark está vazia.")

    colunas = [
        "algoritmo",
        "complexidade",
        "tamanho_n",
        "criterio",
        "ordem",
        "tempo_ms",
        "tempo_s",
        "comparacoes",
        "trocas",
        "atribuicoes",
        "tipo_medicao",
    ]

    with open(caminho, mode="w", newline="", encoding="utf-8-sig") as f_out:
        writer = csv.DictWriter(f_out, fieldnames=colunas)
        writer.writeheader()
        writer.writerows(resultados)

    return caminho.resolve()
