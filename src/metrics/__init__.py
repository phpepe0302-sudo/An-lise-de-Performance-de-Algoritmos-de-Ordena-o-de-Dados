"""
Pacote de métricas, instrumentação e benchmarks de desempenho.
"""

from .tracker import ContadorOperacoes, ResultadoOrdenacao
from .benchmark import (
    executar_bateria_benchmark,
    salvar_resultados_benchmark_csv,
    preparar_amostra_tamanho,
    TAMANHOS_PADRAO,
)

__all__ = [
    "ContadorOperacoes",
    "ResultadoOrdenacao",
    "executar_bateria_benchmark",
    "salvar_resultados_benchmark_csv",
    "preparar_amostra_tamanho",
    "TAMANHOS_PADRAO",
]
