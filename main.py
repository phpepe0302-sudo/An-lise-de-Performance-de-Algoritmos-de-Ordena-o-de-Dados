"""
Ponto de Entrada Principal da Aplicação.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
Tema: Focos de Incêndio Detectados por Satélite (INPE) - Rio Grande do Sul (2023-2024).

Como executar:
    python main.py               -> Abre o Menu Interativo (CLI)
    python main.py --dashboard   -> Abre o Painel Web Interativo no Navegador (Streamlit)
    python main.py --test        -> Executa a suíte de testes unitários automatizados
    python main.py --relatorio-codigo -> Gera o arquivo relatorio_codigo.txt com linhas numeradas
    python main.py --resumo      -> Exibe o resumo estatístico básico da base
    python main.py --relatorio   -> Exibe o relatório detalhado (biomas, top 10, mensal) e gera PNGs
    python main.py --benchmark   -> Executa bateria de benchmark N=[1k..50k], salva CSV e gráficos PNG
"""

import argparse
import sys
import unittest
from datetime import datetime
from pathlib import Path

# Garante que a raiz do projeto esteja no sys.path
DIRETORIO_RAIZ = Path(__file__).resolve().parent
if str(DIRETORIO_RAIZ) not in sys.path:
    sys.path.insert(0, str(DIRETORIO_RAIZ))

from src.data_loader import carregar_dados_queimadas, exibir_resumo_base
from src.metrics.benchmark import (
    executar_bateria_benchmark,
    salvar_resultados_benchmark_csv,
    TAMANHOS_PADRAO,
)
from src.ui.cli import iniciar_cli
from src.visualization.analytics import formatar_relatorio_analitico
from src.visualization.charts import (
    gerar_grafico_biomas,
    gerar_grafico_top10_municipios,
    gerar_grafico_mensal,
    gerar_grafico_tempo_execucao,
    gerar_grafico_comparacoes,
    gerar_painel_performance_completo,
)


def obter_caminhos_padrao() -> tuple[Path, Path]:
    """Retorna os caminhos dos CSVs de 2023 e 2024."""
    p2023 = DIRETORIO_RAIZ / "data" / "raw" / "focos_br_rs_ref_2023.csv"
    p2024 = DIRETORIO_RAIZ / "data" / "raw" / "focos_br_rs_ref_2024.csv"
    return p2023, p2024


def executar_dashboard() -> None:
    """Inicia o dashboard web interativo do Streamlit."""
    import subprocess
    app_path = DIRETORIO_RAIZ / "app.py"
    print("\n>>> Iniciando Painel Web Interativo (Streamlit) no navegador...")
    print(f"    Arquivo: {app_path}\n")
    cmd = [sys.executable, "-m", "streamlit", "run", str(app_path)]
    subprocess.run(cmd)


def executar_testes() -> None:
    """Descobre e executa todos os testes unitários do projeto."""
    print("\n>>> Executando suíte completa de testes unitários...\n")
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(DIRETORIO_RAIZ / "tests"))
    runner = unittest.TextTestRunner(verbosity=2)
    resultado = runner.run(suite)
    if not resultado.wasSuccessful():
        sys.exit(1)


def exibir_resumo() -> None:
    """Carrega os dados e imprime o resumo descritivo no terminal."""
    p2023, p2024 = obter_caminhos_padrao()
    print("\n>>> Carregando base consolidada do INPE (2023 e 2024)...")
    dados = carregar_dados_queimadas([p2023, p2024])
    exibir_resumo_base(dados)


def executar_relatorio_completo() -> None:
    """Calcula e exibe o relatório detalhado dos dados e salva os 3 gráficos PNG."""
    p2023, p2024 = obter_caminhos_padrao()
    dados = carregar_dados_queimadas([p2023, p2024])

    print("\n" + formatar_relatorio_analitico(dados))

    dir_charts = DIRETORIO_RAIZ / "results" / "charts"
    dir_charts.mkdir(parents=True, exist_ok=True)

    print("\n>>> Gerando gráficos de dados com Matplotlib em results/charts/...")
    f1 = gerar_grafico_biomas(dados, dir_charts / "focos_por_bioma.png")
    f2 = gerar_grafico_top10_municipios(dados, dir_charts / "top10_municipios.png")
    f3 = gerar_grafico_mensal(dados, dir_charts / "focos_por_mes_ano.png")

    print(" [✓] 3 Gráficos salvos com sucesso:")
    print(f"     • Biomas           : {f1}")
    print(f"     • Top 10 Municípios: {f2}")
    print(f"     • Série Mensal     : {f3}\n")


def executar_benchmark_completo() -> None:
    """Executa a bateria de benchmark N=[1k..50k], salva CSV e os 3 gráficos de complexidade."""
    p2023, p2024 = obter_caminhos_padrao()
    dados = carregar_dados_queimadas([p2023, p2024])

    print("\n>>> Iniciando Bateria de Benchmark de Complexidade [O(n²) vs O(n log n)]...")
    print("    Tamanhos avaliados: 1.000, 5.000, 10.000, 25.000, 50.000 registros.\n")

    resultados = executar_bateria_benchmark(dados, callback_progresso=print)

    dir_reports = DIRETORIO_RAIZ / "results" / "reports"
    dir_charts = DIRETORIO_RAIZ / "results" / "charts"
    dir_reports.mkdir(parents=True, exist_ok=True)
    dir_charts.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho_csv = dir_reports / f"benchmark_performance_{timestamp}.csv"
    salvar_resultados_benchmark_csv(resultados, caminho_csv)

    print("\n>>> Gerando gráficos de complexidade com Matplotlib...")
    g1 = gerar_grafico_tempo_execucao(resultados, dir_charts / "grafico_tempo_execucao.png")
    g2 = gerar_grafico_comparacoes(resultados, dir_charts / "grafico_comparacoes.png")
    g3 = gerar_painel_performance_completo(resultados, dir_charts / "painel_comparativo_completo.png")

    print("\n" + "=" * 70)
    print(" [✓] BATERIA DE BENCHMARK FINALIZADA COM SUCESSO! ".center(70, "="))
    print("=" * 70)
    print(f" • Tabela de Resultados (CSV): {caminho_csv}")
    print(f" • Gráfico de Tempo (PNG)    : {g1}")
    print(f" • Gráfico de Comparações    : {g2}")
    print(f" • Painel Completo (PNG)     : {g3}")
    print("=" * 70 + "\n")


def main() -> None:
    """Função principal com tratamento de argumentos de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Sistema de Análise de Performance de Algoritmos de Ordenação (INPE - RS)",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--relatorio-codigo",
        action="store_true",
        help="Gera o arquivo relatorio_codigo.txt com todo o código-fonte numerado"
    )
    parser.add_argument(
        "--dashboard", "-d",
        action="store_true",
        help="Inicia o painel web interativo no navegador (Streamlit)"
    )
    parser.add_argument(
        "--test", "-t",
        action="store_true",
        help="Executa a suíte de testes unitários automatizados"
    )
    parser.add_argument(
        "--resumo", "-s",
        action="store_true",
        help="Exibe apenas o resumo estatístico básico da base"
    )
    parser.add_argument(
        "--relatorio", "-r",
        action="store_true",
        help="Exibe relatório detalhado dos dados (biomas, top 10, mensal) e salva gráficos PNG"
    )
    parser.add_argument(
        "--benchmark", "-b",
        action="store_true",
        help="Executa bateria de benchmarks N=[1k..50k], salva CSV e gráficos PNG de complexidade"
    )

    args = parser.parse_args()

    try:
        if args.dashboard:
            executar_dashboard()
        elif args.relatorio_codigo:
            from gerar_relatorio_codigo import gerar_relatorio_codigo
            destino = DIRETORIO_RAIZ / "relatorio_codigo.txt"
            arqs, lins = gerar_relatorio_codigo(destino)
            print(f"\n[✓] Relatório de código gerado em {destino} ({arqs} arquivos, {lins:,} linhas).\n".replace(",", "."))
        elif args.test:
            executar_testes()
        elif args.resumo:
            exibir_resumo()
        elif args.relatorio:
            executar_relatorio_completo()
        elif args.benchmark:
            executar_benchmark_completo()
        else:
            iniciar_cli()
    except KeyboardInterrupt:
        print("\n\nPrograma interrompido pelo usuário. Até logo!")
        sys.exit(0)
    except Exception as exc:
        print(f"\n[ERRO CRÍTICO NÃO TRATADO] {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
