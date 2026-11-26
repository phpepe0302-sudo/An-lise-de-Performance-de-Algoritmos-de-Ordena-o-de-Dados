"""
Funções e Chaves de Comparação para Ordenação.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, Dict


def chave_data_hora(registro: Dict[str, Any]) -> datetime:
    """Extrai o campo data_hora (datetime nativo comparável)."""
    return registro.get("data_hora", datetime.min)


def chave_municipio(registro: Dict[str, Any]) -> str:
    """Extrai o nome do município tratado."""
    return str(registro.get("municipio", "")).upper()


def chave_bioma(registro: Dict[str, Any]) -> str:
    """Extrai o nome do bioma tratado."""
    return str(registro.get("bioma", "")).upper()


def chave_latitude(registro: Dict[str, Any]) -> float:
    """Extrai latitude como float."""
    lat = registro.get("lat")
    return float(lat) if lat is not None else float("-inf")


def chave_longitude(registro: Dict[str, Any]) -> float:
    """Extrai longitude como float."""
    lon = registro.get("lon")
    return float(lon) if lon is not None else float("-inf")


# Mapeamento amigável para uso dinâmico via CLI ou Dashboard
CRITERIOS_DISPONIVEIS: Dict[str, Callable[[Dict[str, Any]], Any]] = {
    "data_hora": chave_data_hora,
    "municipio": chave_municipio,
    "bioma": chave_bioma,
    "latitude": chave_latitude,
    "longitude": chave_longitude,
}
