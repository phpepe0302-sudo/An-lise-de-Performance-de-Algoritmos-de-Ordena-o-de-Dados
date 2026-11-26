"""
Módulo de exportação de dados e resultados para CSV.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


def exportar_registros_csv(
    registros: List[Dict[str, Any]],
    caminho_arquivo: str | Path
) -> Path:
    """
    Exporta uma lista de registros de queimadas ordenada para um arquivo CSV.

    Parâmetros:
        registros: Lista de dicionários de queimadas.
        caminho_arquivo: Caminho onde o CSV será salvo.

    Retorna:
        Path do arquivo salvo com sucesso.
    """
    caminho = Path(caminho_arquivo)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    if not registros:
        raise ValueError("A lista de registros para exportação está vazia.")

    # Define colunas padrão na ordem correta
    colunas_preferenciais = [
        "id",
        "data_hora",
        "municipio",
        "bioma",
        "lat",
        "lon",
        "estado",
        "pais",
        "arquivo_origem",
    ]

    # Coleta todas as chaves presentes nos registros
    todas_chaves = set()
    for reg in registros:
        todas_chaves.update(reg.keys())

    # Organiza cabeçalho mantendo a ordem preferencial
    cabecalho = [col for col in colunas_preferenciais if col in todas_chaves]
    for col in sorted(todas_chaves):
        if col not in cabecalho:
            cabecalho.append(col)

    with open(caminho, mode="w", newline="", encoding="utf-8-sig") as f_out:
        writer = csv.writer(f_out)
        writer.writerow(cabecalho)

        for reg in registros:
            linha = []
            for col in cabecalho:
                val = reg.get(col, "")
                if isinstance(val, datetime):
                    linha.append(val.strftime("%Y-%m-%d %H:%M:%S"))
                elif val is None:
                    linha.append("")
                else:
                    linha.append(str(val))
            writer.writerow(linha)

    return caminho.resolve()


def exportar_tabela_comparativa_csv(
    linhas_tabela: List[Dict[str, Any]],
    caminho_arquivo: str | Path
) -> Path:
    """
    Exporta a tabela comparativa de desempenho dos algoritmos para CSV.
    """
    caminho = Path(caminho_arquivo)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    if not linhas_tabela:
        raise ValueError("A tabela comparativa está vazia.")

    colunas = [
        "algoritmo",
        "tamanho_n",
        "criterio",
        "ordem",
        "tempo_ms",
        "tempo_s",
        "comparacoes",
        "trocas",
        "atribuicoes",
    ]

    with open(caminho, mode="w", newline="", encoding="utf-8-sig") as f_out:
        writer = csv.DictWriter(f_out, fieldnames=colunas)
        writer.writeheader()
        writer.writerows(linhas_tabela)

    return caminho.resolve()
