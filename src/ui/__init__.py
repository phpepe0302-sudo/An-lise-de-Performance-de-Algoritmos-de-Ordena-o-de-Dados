"""
Pacote de interface de usuário (CLI, exportador e dashboard).
"""

from .cli import AplicacaoCLI, iniciar_cli
from .exporter import exportar_registros_csv, exportar_tabela_comparativa_csv

__all__ = [
    "AplicacaoCLI",
    "iniciar_cli",
    "exportar_registros_csv",
    "exportar_tabela_comparativa_csv",
]
