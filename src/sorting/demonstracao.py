"""
Script de demonstração e execução dos algoritmos de ordenação sobre a base do INPE (RS).
"""

import sys
from pathlib import Path

# Adiciona a raiz do projeto ao sys.path para suportar execução direta ou via módulo
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.data_loader import carregar_dados_queimadas, exibir_resumo_base
from src.criteria import chave_data_hora, chave_municipio, chave_bioma
from src.sorting import (
    BubbleSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
)


def demonstrar_algoritmos():
    # 1. Carrega a base real unificada de 2023 e 2024
    base_dir = Path(__file__).resolve().parent.parent.parent
    arq_2023 = base_dir / "data" / "raw" / "focos_br_rs_ref_2023.csv"
    arq_2024 = base_dir / "data" / "raw" / "focos_br_rs_ref_2024.csv"

    print("\n>>> Carregando base de focos de queimada do RS...")
    dados = carregar_dados_queimadas([arq_2023, arq_2024])
    total_registros = len(dados)
    print(f">>> Base unificada carregada com sucesso: {total_registros:,} registros.\n")

    # Instancia os algoritmos
    algoritmos = [
        ("Bubble Sort (amostra)", BubbleSort(), 1000),     # Limitado a 1.000 para segurança O(n²)
        ("Insertion Sort (amostra)", InsertionSort(), 1000), # Limitado a 1.000 para segurança O(n²)
        ("Merge Sort (base total)", MergeSort(), None),     # Base completa (3.397)
        ("Quick Sort (base total)", QuickSort(), None),     # Base completa (3.397)
        ("Heap Sort (base total)", HeapSort(), None),       # Base completa (3.397)
    ]

    print("=" * 82)
    print(" DEMONSTRAÇÃO DE DESEMPENHO DOS ALGORITMOS DE ORDENAÇÃO ".center(82, "="))
    print(" Critério: Data/Hora cronológica (Crescente) ".center(82, "-"))
    print("=" * 82)
    print(f"{'Algoritmo':<27} | {'N':>6} | {'Tempo (ms)':>12} | {'Comparações':>13} | {'Trocas/Atrib':>15}")
    print("-" * 82)

    for rotulo, algo, limite in algoritmos:
        resultado = algo.ordenar(dados, key=chave_data_hora, reverse=False, limite=limite)
        trocas_atrib = f"{resultado.trocas:,}/{resultado.atribuicoes:,}".replace(",", ".")
        print(
            f"{rotulo:<27} | "
            f"{resultado.tamanho_entrada:>6} | "
            f"{resultado.tempo_execucao_ms:>12.3f} | "
            f"{resultado.comparacoes:>13,} | "
            f"{trocas_atrib:>15}"
        )

    print("=" * 82)

    # Demonstração por outro critério (Município alfabético decrescente)
    print("\n" + "=" * 82)
    print(" DEMONSTRAÇÃO COM CRITÉRIO ALFABÉTICO: Município (Decrescente) ".center(82, "="))
    print("=" * 82)
    quick = QuickSort()
    res_municipio = quick.ordenar(dados, key=chave_municipio, reverse=True)
    print(res_municipio.formatar_relatorio())

    print("\nTop 5 primeiros registros ordenados por Município (Z -> A):")
    for idx, reg in enumerate(res_municipio.dados[:5], start=1):
        dt_str = reg["data_hora"].strftime("%d/%m/%Y %H:%M")
        print(f" {idx}. {reg['municipio']:<25} | Data: {dt_str} | Bioma: {reg['bioma']}")
    print("=" * 82)


if __name__ == "__main__":
    demonstrar_algoritmos()
