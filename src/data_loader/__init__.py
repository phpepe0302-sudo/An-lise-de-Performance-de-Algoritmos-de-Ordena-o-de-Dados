"""
Módulo de carregamento, validação e tratamento de dados de focos de queimadas (INPE).
"""

from .loader import (
    carregar_dados_queimadas,
    carregar_arquivo_csv,
    gerar_resumo_base,
    exibir_resumo_base,
    DataLoaderError,
    DataFileNotFoundError,
    EmptyDataError,
    MissingColumnError,
    DataEncodingError,
)

__all__ = [
    "carregar_dados_queimadas",
    "carregar_arquivo_csv",
    "gerar_resumo_base",
    "exibir_resumo_base",
    "DataLoaderError",
    "DataFileNotFoundError",
    "EmptyDataError",
    "MissingColumnError",
    "DataEncodingError",
]
