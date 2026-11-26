"""
Pacote de relatórios analíticos, gráficos e visualização.
"""

from .analytics import (
    calcular_estatisticas_detalhadas,
    formatar_relatorio_analitico,
)
from .charts import (
    gerar_grafico_biomas,
    gerar_grafico_top10_municipios,
    gerar_grafico_mensal,
    gerar_grafico_tempo_execucao,
    gerar_grafico_comparacoes,
    gerar_painel_performance_completo,
)

__all__ = [
    "calcular_estatisticas_detalhadas",
    "formatar_relatorio_analitico",
    "gerar_grafico_biomas",
    "gerar_grafico_top10_municipios",
    "gerar_grafico_mensal",
    "gerar_grafico_tempo_execucao",
    "gerar_grafico_comparacoes",
    "gerar_painel_performance_completo",
]
