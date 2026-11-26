"""
Módulo de Geração de Gráficos com Matplotlib.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List

import matplotlib
# Configura backend headless para salvar arquivos PNG sem depender de janela gráfica do sistema
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from src.visualization.analytics import calcular_estatisticas_detalhadas


# Paleta de cores padronizada e acessível
CORES_ALGORITMOS = {
    "Bubble Sort": "#E63946",     # Vermelho vibrante
    "Insertion Sort": "#F4A261",  # Laranja
    "Merge Sort": "#457B9D",      # Azul ardósia
    "Quick Sort": "#2A9D8F",      # Verde azulado
    "Heap Sort": "#9B5DE5",       # Roxo
}

MARCADORES_ALGORITMOS = {
    "Bubble Sort": "o",
    "Insertion Sort": "s",
    "Merge Sort": "^",
    "Quick Sort": "D",
    "Heap Sort": "v",
}


# =====================================================================
# Gráficos de Análise Exploratória dos Dados
# =====================================================================

def gerar_grafico_biomas(dados: List[Dict[str, Any]], caminho_saida: Path) -> Path:
    """Gera gráfico de pizza/rosca com a distribuição de focos por bioma."""
    stats = calcular_estatisticas_detalhadas(dados)
    biomas = list(stats["biomas"].keys())
    quantidades = [v["quantidade"] for v in stats["biomas"].values()]

    fig, ax = plt.subplots(figsize=(7, 6))
    cores = ["#2A9D8F", "#E76F51", "#E9C46A", "#264653"][:len(biomas)]

    wedges, texts, autotexts = ax.pie(
        quantidades,
        labels=biomas,
        autopct="%1.1f%%",
        startangle=140,
        colors=cores,
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
        textprops=dict(fontsize=11, weight="bold")
    )

    for at in autotexts:
        at.set_color("white")

    total = stats["total"]
    ax.set_title(
        f"Distribuição de Focos por Bioma no RS (2023 - 2024)\nTotal: {total:,} registros",
        fontsize=13, weight="bold", pad=15
    )

    plt.tight_layout()
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(caminho_saida, dpi=300)
    plt.close(fig)
    return caminho_saida.resolve()


def gerar_grafico_top10_municipios(dados: List[Dict[str, Any]], caminho_saida: Path) -> Path:
    """Gera gráfico de barras horizontais com o Top 10 municípios com mais focos."""
    stats = calcular_estatisticas_detalhadas(dados)
    top10 = stats["top10_municipios"]

    municipios = [item[0] for item in reversed(top10)]
    quantidades = [item[1] for item in reversed(top10)]

    fig, ax = plt.subplots(figsize=(9, 6))
    barras = ax.barh(municipios, quantidades, color="#457B9D", edgecolor="#1D3557", height=0.65)

    # Anotações dos valores ao final de cada barra
    for barra in barras:
        largura = barra.get_width()
        ax.text(
            largura + (max(quantidades) * 0.01),
            barra.get_y() + barra.get_height() / 2,
            f"{int(largura):,}".replace(",", "."),
            ha="left", va="center", fontsize=9, weight="bold", color="#1D3557"
        )

    ax.set_title("Top 10 Municípios com Maior Incidência de Queimadas (RS)", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Número de Focos Detectados (INPE)", fontsize=11, labelpad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(caminho_saida, dpi=300)
    plt.close(fig)
    return caminho_saida.resolve()


def gerar_grafico_mensal(dados: List[Dict[str, Any]], caminho_saida: Path) -> Path:
    """Gera gráfico de linha da série temporal mensal de queimadas de 2023 a 2024."""
    stats = calcular_estatisticas_detalhadas(dados)
    meses = list(stats["focos_por_mes_ano"].keys())
    focos = list(stats["focos_por_mes_ano"].values())

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(meses, focos, marker="o", color="#E63946", linewidth=2.2, markersize=6, label="Focos Mensais")

    ax.set_title("Evolução Mensal de Queimadas Detectadas no RS (2023 - 2024)", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Ano / Mês", fontsize=11, labelpad=10)
    ax.set_ylabel("Quantidade de Focos", fontsize=11, labelpad=10)
    ax.grid(True, linestyle="--", alpha=0.6)
    plt.xticks(rotation=45, ha="right", fontsize=9)

    # Destaque para pico máximo
    if focos:
        max_idx = focos.index(max(focos))
        ax.annotate(
            f"Pico: {focos[max_idx]} focos",
            xy=(max_idx, focos[max_idx]),
            xytext=(max_idx - 1.5, focos[max_idx] + (max(focos) * 0.08)),
            arrowprops=dict(facecolor="#1D3557", shrink=0.08, width=1.5, headwidth=6),
            fontsize=10, weight="bold", color="#1D3557"
        )

    plt.tight_layout()
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(caminho_saida, dpi=300)
    plt.close(fig)
    return caminho_saida.resolve()


# =====================================================================
# Gráficos de Performance Assintótica (O(n²) vs O(n log n))
# =====================================================================

def agrupar_por_algoritmo(resultados: List[Dict[str, Any]]) -> Dict[str, Dict[str, List[Any]]]:
    """Organiza a lista de resultados em séries por algoritmo."""
    series: Dict[str, Dict[str, List[Any]]] = {}
    for r in resultados:
        algo = r["algoritmo"]
        if algo not in series:
            series[algo] = {
                "n": [],
                "tempo_ms": [],
                "tempo_s": [],
                "comparacoes": [],
                "trocas": [],
                "atribuicoes": [],
                "complexidade": r.get("complexidade", ""),
            }
        series[algo]["n"].append(r["tamanho_n"])
        series[algo]["tempo_ms"].append(r["tempo_ms"])
        series[algo]["tempo_s"].append(r["tempo_s"])
        series[algo]["comparacoes"].append(r["comparacoes"])
        series[algo]["trocas"].append(r["trocas"])
        series[algo]["atribuicoes"].append(r["atribuicoes"])
    return series


def gerar_grafico_tempo_execucao(
    resultados: List[Dict[str, Any]],
    caminho_saida: Path
) -> Path:
    """
    Gera gráfico de tempo de execução vs N, demonstrando a explosão
    quadrática de Bubble e Insertion Sort frente à estabilidade de Merge, Quick e Heap.
    """
    series = agrupar_por_algoritmo(resultados)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    for algo, dados in series.items():
        cor = CORES_ALGORITMOS.get(algo, "#333333")
        marcador = MARCADORES_ALGORITMOS.get(algo, "o")
        compl = dados["complexidade"]
        label = f"{algo} [{compl}]"

        # Painel 1: Escala Linear
        ax1.plot(
            dados["n"], dados["tempo_ms"],
            marker=marcador, color=cor, linewidth=2.0, markersize=6, label=label
        )

        # Painel 2: Escala Logarítmica (Log-Log)
        ax2.plot(
            dados["n"], dados["tempo_ms"],
            marker=marcador, color=cor, linewidth=2.0, markersize=6, label=label
        )

    # Configuração Painel 1 (Linear)
    ax1.set_title("Tempo de Execução vs N (Escala Linear)\nExplosão O(n²) vs O(n log n)", fontsize=12, weight="bold")
    ax1.set_xlabel("Tamanho da Entrada (N)", fontsize=10)
    ax1.set_ylabel("Tempo de Execução (milissegundos)", fontsize=10)
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=9)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))

    # Configuração Painel 2 (Logarítmica)
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_title("Tempo de Execução vs N (Escala Log-Log)\nInclinação da Complexidade Assintótica", fontsize=12, weight="bold")
    ax2.set_xlabel("Tamanho da Entrada (N) [Escala Log]", fontsize=10)
    ax2.set_ylabel("Tempo (ms) [Escala Log]", fontsize=10)
    ax2.grid(True, which="both", linestyle="--", alpha=0.5)
    ax2.legend(loc="upper left", fontsize=9)

    plt.suptitle("Análise Comparativa de Tempo: Algoritmos de Ordenação Manuais", fontsize=14, weight="bold", y=1.02)
    plt.tight_layout()

    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(caminho_saida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return caminho_saida.resolve()


def gerar_grafico_comparacoes(
    resultados: List[Dict[str, Any]],
    caminho_saida: Path
) -> Path:
    """
    Gera gráfico comparando o número de comparações de chaves efetuadas em função de N.
    """
    series = agrupar_por_algoritmo(resultados)

    fig, ax = plt.subplots(figsize=(10, 6))

    for algo, dados in series.items():
        cor = CORES_ALGORITMOS.get(algo, "#333333")
        marcador = MARCADORES_ALGORITMOS.get(algo, "o")
        compl = dados["complexidade"]
        label = f"{algo} [{compl}]"

        ax.plot(
            dados["n"], dados["comparacoes"],
            marker=marcador, color=cor, linewidth=2.2, markersize=6, label=label
        )

    ax.set_title("Número de Comparações de Chaves vs Tamanho da Entrada (N)", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Tamanho da Entrada (N)", fontsize=11, labelpad=10)
    ax.set_ylabel("Quantidade Total de Comparações", fontsize=11, labelpad=10)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", fontsize=10)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{int(y):,}"))

    plt.tight_layout()
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(caminho_saida, dpi=300)
    plt.close(fig)
    return caminho_saida.resolve()


def gerar_painel_performance_completo(
    resultados: List[Dict[str, Any]],
    caminho_saida: Path
) -> Path:
    """
    Gera um painel executivo com 4 subplots consolidando todas as dimensões de performance:
    1. Tempo Linear
    2. Tempo Log-Log
    3. Comparações
    4. Atribuições e Movimentações
    """
    series = agrupar_por_algoritmo(resultados)

    fig, axs = plt.subplots(2, 2, figsize=(16, 11))

    for algo, dados in series.items():
        cor = CORES_ALGORITMOS.get(algo, "#333333")
        marcador = MARCADORES_ALGORITMOS.get(algo, "o")
        label = f"{algo} [{dados['complexidade']}]"

        # (0, 0) Tempo Linear
        axs[0, 0].plot(dados["n"], dados["tempo_ms"], marker=marcador, color=cor, label=label, linewidth=1.8)

        # (0, 1) Tempo Logarítmico
        axs[0, 1].plot(dados["n"], dados["tempo_ms"], marker=marcador, color=cor, label=label, linewidth=1.8)

        # (1, 0) Comparações
        axs[1, 0].plot(dados["n"], dados["comparacoes"], marker=marcador, color=cor, label=label, linewidth=1.8)

        # (1, 1) Atribuições
        axs[1, 1].plot(dados["n"], dados["atribuicoes"], marker=marcador, color=cor, label=label, linewidth=1.8)

    # Subplot 0,0: Tempo Linear
    axs[0, 0].set_title("Tempo de Execução (Escala Linear)", weight="bold", fontsize=11)
    axs[0, 0].set_xlabel("N")
    axs[0, 0].set_ylabel("Tempo (ms)")
    axs[0, 0].grid(True, linestyle="--", alpha=0.5)
    axs[0, 0].legend(fontsize=8)
    axs[0, 0].xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))

    # Subplot 0,1: Tempo Log-Log
    axs[0, 1].set_xscale("log")
    axs[0, 1].set_yscale("log")
    axs[0, 1].set_title("Tempo de Execução (Escala Log-Log)", weight="bold", fontsize=11)
    axs[0, 1].set_xlabel("N (Log)")
    axs[0, 1].set_ylabel("Tempo (ms) (Log)")
    axs[0, 1].grid(True, which="both", linestyle="--", alpha=0.5)
    axs[0, 1].legend(fontsize=8)

    # Subplot 1,0: Comparações
    axs[1, 0].set_title("Total de Comparações", weight="bold", fontsize=11)
    axs[1, 0].set_xlabel("N")
    axs[1, 0].set_ylabel("Comparações")
    axs[1, 0].grid(True, linestyle="--", alpha=0.5)
    axs[1, 0].legend(fontsize=8)
    axs[1, 0].xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
    axs[1, 0].yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{int(y):,}"))

    # Subplot 1,1: Atribuições
    axs[1, 1].set_title("Total de Atribuições / Deslocamentos", weight="bold", fontsize=11)
    axs[1, 1].set_xlabel("N")
    axs[1, 1].set_ylabel("Atribuições")
    axs[1, 1].grid(True, linestyle="--", alpha=0.5)
    axs[1, 1].legend(fontsize=8)
    axs[1, 1].xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
    axs[1, 1].yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{int(y):,}"))

    plt.suptitle(
        "PAINEL INTEGRADO DE PERFORMANCE DE ALGORITMOS DE ORDENAÇÃO\n"
        "Comparações empíricas com dados reais do INPE (RS)",
        fontsize=14, weight="bold", y=0.99
    )
    plt.tight_layout()

    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(caminho_saida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return caminho_saida.resolve()
