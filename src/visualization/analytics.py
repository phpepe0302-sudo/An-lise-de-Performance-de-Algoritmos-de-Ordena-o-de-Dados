"""
Módulo de Análise Exploratória e Relatórios Estatísticos dos Dados de Queimadas.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple


def calcular_estatisticas_detalhadas(dados: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calcula agregações analíticas da base de focos de queimada:
    - Focos por bioma (totais e percentuais);
    - Ranking dos 10 municípios com maior incidência;
    - Evolução temporal mensal (mês/ano) de 2023 a 2024.

    Parâmetros:
        dados: Lista estruturada de registros do INPE.

    Retorna:
        Dicionário com as métricas consolidadas.
    """
    total = len(dados)
    if total == 0:
        return {
            "total": 0,
            "biomas": {},
            "top10_municipios": [],
            "focos_por_mes_ano": {},
        }

    contador_bioma: Dict[str, int] = Counter()
    contador_muni: Dict[str, int] = Counter()
    contador_mes_ano: Dict[str, int] = defaultdict(int)

    for reg in dados:
        # Bioma
        bioma = reg.get("bioma", "Desconhecido")
        contador_bioma[bioma] += 1

        # Município
        muni = reg.get("municipio", "Desconhecido")
        contador_muni[muni] += 1

        # Mês/Ano (YYYY-MM)
        dt = reg.get("data_hora")
        if isinstance(dt, datetime):
            chave_mes = dt.strftime("%Y-%m")
            contador_mes_ano[chave_mes] += 1

    # Top 10 municípios mais afetados
    top10_municipios: List[Tuple[str, int, float]] = []
    for muni, qtd in contador_muni.most_common(10):
        pct = (qtd / total) * 100
        top10_municipios.append((muni, qtd, pct))

    # Biomas com percentuais
    biomas_info: Dict[str, Dict[str, Any]] = {}
    for bioma, qtd in contador_bioma.items():
        biomas_info[bioma] = {
            "quantidade": qtd,
            "percentual": (qtd / total) * 100
        }

    # Ordena meses cronologicamente
    meses_ordenados = dict(sorted(contador_mes_ano.items(), key=lambda x: x[0]))

    return {
        "total": total,
        "biomas": biomas_info,
        "top10_municipios": top10_municipios,
        "focos_por_mes_ano": meses_ordenados,
    }


def formatar_relatorio_analitico(dados: List[Dict[str, Any]]) -> str:
    """
    Gera uma representação textual formatada do relatório analítico
    para exibição no terminal.
    """
    stats = calcular_estatisticas_detalhadas(dados)
    total = stats["total"]
    largura = 74

    linhas = [
        "=" * largura,
        " RELATÓRIO ANALÍTICO DETALHADO DOS FOCOS DE INCÊNDIO (RS) ".center(largura, "="),
        "=" * largura,
        f" Total de focos analisados: {total:,}".replace(",", "."),
        "",
        "-" * largura,
        " 1. DISTRIBUIÇÃO POR BIOMA ".center(largura, "-"),
        "-" * largura,
        f"{'Bioma':<30} | {'Focos':>12} | {'Percentual':>14}",
        "-" * largura,
    ]

    for bioma, info in sorted(stats["biomas"].items(), key=lambda x: x[1]["quantidade"], reverse=True):
        qtd = info["quantidade"]
        pct = info["percentual"]
        linhas.append(f"{bioma:<30} | {qtd:>12,} | {pct:>13.2f}%".replace(",", "."))

    linhas.extend([
        "",
        "-" * largura,
        " 2. TOP 10 MUNICÍPIOS COM MAIOR INCIDÊNCIA DE FOCOS ".center(largura, "-"),
        "-" * largura,
        f"{'Posição / Município':<35} | {'Focos':>12} | {'Percentual':>14}",
        "-" * largura,
    ])

    for rank, (muni, qtd, pct) in enumerate(stats["top10_municipios"], start=1):
        nome_formatado = f" {rank:2d}. {muni}"
        linhas.append(f"{nome_formatado:<35} | {qtd:>12,} | {pct:>13.2f}%".replace(",", "."))

    linhas.extend([
        "",
        "-" * largura,
        " 3. EVOLUÇÃO TEMPORAL MENSAL (2023 - 2024) ".center(largura, "-"),
        "-" * largura,
        f"{'Ano / Mês':<20} | {'Focos':>12} | {'Barra Proporcional':<30}",
        "-" * largura,
    ])

    maior_foco_mes = max(stats["focos_por_mes_ano"].values()) if stats["focos_por_mes_ano"] else 1
    for mes_ano, qtd in stats["focos_por_mes_ano"].items():
        # Formatação do nome do mês: 2023-01 -> Jan/2023
        try:
            dt_obj = datetime.strptime(mes_ano, "%Y-%m")
            meses_pt = [
                "", "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
                "Jul", "Ago", "Set", "Out", "Nov", "Dez"
            ]
            nome_mes = f"{meses_pt[dt_obj.month]}/{dt_obj.year}"
        except Exception:
            nome_mes = mes_ano

        tam_barra = int((qtd / maior_foco_mes) * 25)
        barra = "█" * tam_barra
        linhas.append(f"{nome_mes:<20} | {qtd:>12,} | {barra:<30}".replace(",", "."))

    linhas.append("=" * largura)
    return "\n".join(linhas)
