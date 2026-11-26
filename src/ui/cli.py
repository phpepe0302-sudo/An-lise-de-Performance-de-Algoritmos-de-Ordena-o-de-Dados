"""
Interface de Linha de Comando Interativa (CLI).

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from src.criteria import (
    chave_data_hora,
    chave_municipio,
    chave_bioma,
    chave_latitude,
    chave_longitude,
)
from src.data_loader import (
    carregar_dados_queimadas,
    exibir_resumo_base,
    DataLoaderError,
)
from src.metrics.tracker import ResultadoOrdenacao
from src.metrics.benchmark import (
    executar_bateria_benchmark,
    salvar_resultados_benchmark_csv,
    TAMANHOS_PADRAO,
)
from src.sorting import (
    BubbleSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
)
from src.ui.exporter import (
    exportar_registros_csv,
    exportar_tabela_comparativa_csv,
)
from src.visualization.analytics import (
    formatar_relatorio_analitico,
)
from src.visualization.charts import (
    gerar_grafico_biomas,
    gerar_grafico_top10_municipios,
    gerar_grafico_mensal,
    gerar_grafico_tempo_execucao,
    gerar_grafico_comparacoes,
    gerar_painel_performance_completo,
)


MENU_CRITERIOS = {
    "1": ("Data e Hora (cronológica)", "data_hora", chave_data_hora),
    "2": ("Município (alfabética)", "municipio", chave_municipio),
    "3": ("Bioma (alfabética)", "bioma", chave_bioma),
    "4": ("Latitude (geográfica)", "latitude", chave_latitude),
    "5": ("Longitude (geográfica)", "longitude", chave_longitude),
}

MENU_ALGORITMOS = {
    "1": ("Bubble Sort [O(n²)]", BubbleSort),
    "2": ("Insertion Sort [O(n²)]", InsertionSort),
    "3": ("Merge Sort [O(n log n)]", MergeSort),
    "4": ("Quick Sort [O(n log n)]", QuickSort),
    "5": ("Heap Sort [O(n log n)]", HeapSort),
}


def ler_opcao_valida(prompt: str, opcoes_validas: List[str]) -> str:
    """Solicita uma opção ao usuário e repete até que uma entrada válida seja fornecida."""
    opcoes_set = {opt.lower().strip() for opt in opcoes_validas}
    while True:
        try:
            entrada = input(prompt).strip().lower()
            if entrada in opcoes_set:
                return entrada
            print(f" [!] Opção inválida. Digite uma das opções: {', '.join(opcoes_validas)}")
        except (KeyboardInterrupt, EOFError):
            print("\nOperação cancelada pelo usuário.")
            sys.exit(0)


def ler_inteiro_positivo(
    prompt: str,
    minimo: int = 1,
    maximo: Optional[int] = None,
    padrao: Optional[int] = None
) -> int:
    """Lê um número inteiro seguro dentro de um intervalo [minimo, maximo]."""
    while True:
        try:
            texto_padrao = f" [padrão: {padrao}]" if padrao is not None else ""
            entrada = input(f"{prompt}{texto_padrao}: ").strip()

            if entrada == "" and padrao is not None:
                return padrao

            valor = int(entrada)
            if valor < minimo:
                print(f" [!] O valor deve ser maior ou igual a {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f" [!] O valor não pode ser maior que {maximo}.")
                continue

            return valor
        except ValueError:
            print(" [!] Por favor, digite um número inteiro válido.")
        except (KeyboardInterrupt, EOFError):
            print("\nOperação cancelada pelo usuário.")
            sys.exit(0)


def exibir_cabecalho_metricas(resultado: ResultadoOrdenacao, nome_criterio: str, ordem_str: str) -> None:
    """Imprime uma caixa destacada com as métricas da ordenação executada."""
    largura = 78
    print("\n" + "=" * largura)
    print(" RESULTADO DA ORDENAÇÃO E MÉTRICAS DE PERFORMANCE ".center(largura, "="))
    print("=" * largura)
    print(f" • Algoritmo utilizado   : {resultado.algoritmo}")
    print(f" • Critério de ordenação : {nome_criterio} ({ordem_str})")
    print(f" • Registros ordenados   : {resultado.tamanho_entrada:,}".replace(",", "."))
    print(f" • Tempo de execução     : {resultado.tempo_execucao_ms:.3f} ms ({resultado.tempo_execucao_s:.6f} s)")
    print(f" • Comparações de chaves : {resultado.comparacoes:,}".replace(",", "."))
    print(f" • Trocas (swaps)        : {resultado.trocas:,}".replace(",", "."))
    print(f" • Atribuições efetuadas : {resultado.atribuicoes:,}".replace(",", "."))
    print("=" * largura)


def navegar_paginacao(registros: List[Dict[str, Any]], tamanho_pagina: int = 15) -> None:
    """Exibe os registros em tela com paginação interativa."""
    total = len(registros)
    if total == 0:
        print("\n [!] Não há registros para exibir.")
        return

    total_paginas = (total + tamanho_pagina - 1) // tamanho_pagina
    pagina_atual = 1

    while True:
        inicio = (pagina_atual - 1) * tamanho_pagina
        fim = min(inicio + tamanho_pagina, total)
        fatia = registros[inicio:fim]

        largura = 86
        print("\n" + "-" * largura)
        titulo = f" Registros {inicio + 1} a {fim} de {total} (Página {pagina_atual}/{total_paginas}) "
        print(titulo.center(largura, "-"))
        print("-" * largura)
        print(f"{'#':>5} | {'Data / Hora':<19} | {'Município':<24} | {'Bioma':<16} | {'Lat':>8} | {'Lon':>8}")
        print("-" * largura)

        for i, reg in enumerate(fatia, start=inicio + 1):
            dt = reg.get("data_hora")
            dt_str = dt.strftime("%d/%m/%Y %H:%M:%S") if isinstance(dt, datetime) else str(dt)
            muni = str(reg.get("municipio", ""))[:24]
            bioma = str(reg.get("bioma", ""))[:16]
            lat = f"{reg.get('lat', 0.0):.4f}" if reg.get('lat') is not None else "N/D"
            lon = f"{reg.get('lon', 0.0):.4f}" if reg.get('lon') is not None else "N/D"

            print(f"{i:>5} | {dt_str:<19} | {muni:<24} | {bioma:<16} | {lat:>8} | {lon:>8}")

        print("-" * largura)
        print(" [P] Próxima | [A] Anterior | [I] Ir para página | [E] Exportar para CSV | [S] Sair")
        acao = ler_opcao_valida(" Escolha uma ação: ", ["p", "a", "i", "e", "s"])

        if acao == "p":
            if pagina_atual < total_paginas:
                pagina_atual += 1
            else:
                print(" [!] Você já está na última página.")
        elif acao == "a":
            if pagina_atual > 1:
                pagina_atual -= 1
            else:
                print(" [!] Você já está na primeira página.")
        elif acao == "i":
            pagina_atual = ler_inteiro_positivo(
                f" Digite o número da página (1 a {total_paginas})",
                minimo=1,
                maximo=total_paginas
            )
        elif acao == "e":
            solicitar_exportacao(registros)
        elif acao == "s":
            break


def solicitar_exportacao(registros: List[Dict[str, Any]]) -> None:
    """Salva os registros ordenados em CSV em results/exports/."""
    pasta_padrao = Path(__file__).resolve().parent.parent.parent / "results" / "exports"
    pasta_padrao.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_padrao = f"focos_ordenados_{timestamp}.csv"

    nome_arq = input(f" Nome do arquivo CSV [padrão: {nome_padrao}]: ").strip()
    if not nome_arq:
        nome_arq = nome_padrao
    if not nome_arq.lower().endswith(".csv"):
        nome_arq += ".csv"

    caminho_final = pasta_padrao / nome_arq
    try:
        caminho_salvo = exportar_registros_csv(registros, caminho_final)
        print(f"\n [✓] Arquivo exportado com sucesso!")
        print(f"     Caminho: {caminho_salvo} ({len(registros):,} linhas)")
    except Exception as exc:
        print(f"\n [✗] Erro ao exportar para CSV: {exc}")


class AplicacaoCLI:
    """Controlador principal da interface interativa."""

    def __init__(self, dados_iniciais: Optional[List[Dict[str, Any]]] = None):
        self.dados: List[Dict[str, Any]] = dados_iniciais or []
        self.caminho_2023 = Path("data/raw/focos_br_rs_ref_2023.csv")
        self.caminho_2024 = Path("data/raw/focos_br_rs_ref_2024.csv")
        self.pasta_charts = Path("results/charts")
        self.pasta_reports = Path("results/reports")

    def inicializar_dados(self) -> bool:
        if self.dados:
            return True
        try:
            base_dir = Path(__file__).resolve().parent.parent.parent
            p2023 = base_dir / self.caminho_2023
            p2024 = base_dir / self.caminho_2024
            self.dados = carregar_dados_queimadas([p2023, p2024])
            return True
        except DataLoaderError as err:
            print(f"\n[ERRO DE CARREGAMENTO] {err}")
            return False

    def menu_principal(self) -> None:
        if not self.inicializar_dados():
            return

        while True:
            largura = 76
            print("\n" + "=" * largura)
            print(" SISTEMA DE ANÁLISE DE PERFORMANCE DE ORDENAÇÃO (INPE - RS) ".center(largura, "="))
            print("=" * largura)
            print(" 1. Ordenar e Exibir Dados (com paginação e métricas de tempo/trocas)")
            print(" 2. Comparar Todos os Algoritmos no mesmo critério (tabela resumida)")
            print(" 3. Relatório Analítico de Dados (Bioma, Top 10 Municípios, Mês/Ano + PNG)")
            print(" 4. Bateria de Benchmark de Performance [O(n²) vs O(n log n)] + Gráficos")
            print(" 5. Exibir Resumo Estatístico Básico da Base")
            print(" 6. Recarregar Dados dos CSVs")
            print(" 0. Sair do Programa")
            print("=" * largura)

            opcao = ler_opcao_valida(" Escolha uma opção (0-6): ", ["1", "2", "3", "4", "5", "6", "0"])

            if opcao == "1":
                self.fluxo_ordenacao_individual()
            elif opcao == "2":
                self.fluxo_comparativo_geral()
            elif opcao == "3":
                self.fluxo_relatorio_analitico()
            elif opcao == "4":
                self.fluxo_benchmark_complexidade()
            elif opcao == "5":
                exibir_resumo_base(self.dados)
                input("\nPressione [Enter] para voltar ao menu...")
            elif opcao == "6":
                self.dados = []
                self.inicializar_dados()
                input("\nPressione [Enter] para continuar...")
            elif opcao == "0":
                print("\nEncerrando o programa. Bom trabalho acadêmico!\n")
                break

    # -----------------------------------------------------------------
    # Fluxo 1: Ordenação Individual com Paginação
    # -----------------------------------------------------------------

    def fluxo_ordenacao_individual(self) -> None:
        total_disponivel = len(self.dados)

        print("\n [1/4] Escolha o CRITÉRIO de ordenação:")
        for k, (nome_legivel, _, _) in MENU_CRITERIOS.items():
            print(f"   {k}. {nome_legivel}")
        opc_crit = ler_opcao_valida(" Critério (1-5): ", list(MENU_CRITERIOS.keys()))
        nome_criterio, id_criterio, func_chave = MENU_CRITERIOS[opc_crit]

        print("\n [2/4] Escolha o ALGORITMO de ordenação:")
        for k, (nome_algo, _) in MENU_ALGORITMOS.items():
            print(f"   {k}. {nome_algo}")
        opc_algo = ler_opcao_valida(" Algoritmo (1-5): ", list(MENU_ALGORITMOS.keys()))
        nome_algoritmo, classe_algo = MENU_ALGORITMOS[opc_algo]

        print("\n [3/4] Escolha a ORDEM:")
        print("   1. Crescente\n   2. Decrescente")
        opc_ordem = ler_opcao_valida(" Ordem (1-2): ", ["1", "2"])
        reverse = (opc_ordem == "2")
        ordem_str = "Decrescente" if reverse else "Crescente"

        print(f"\n [4/4] Quantidade de registros a processar:")
        print(f"   Base total disponível: {total_disponivel:,} registros.")

        limite: Optional[int] = None
        if opc_algo in ["1", "2"]:
            print(f"\n [AVISO DE DESEMPENHO] O algoritmo {nome_algoritmo} possui complexidade O(n²).")
            usar_amostra = ler_opcao_valida(" Deseja limitar o tamanho da amostra? (s/n): ", ["s", "n"])
            if usar_amostra == "s":
                limite = ler_inteiro_positivo(
                    " Digite o tamanho da amostra desejada",
                    minimo=10,
                    maximo=total_disponivel,
                    padrao=1000
                )
        else:
            usar_filtro = ler_opcao_valida(
                " Deseja processar toda a base ou uma amostra? ([t]otal / [a]mostra): ",
                ["t", "a"]
            )
            if usar_filtro == "a":
                limite = ler_inteiro_positivo(
                    " Digite o tamanho da amostra desejada",
                    minimo=10,
                    maximo=total_disponivel,
                    padrao=1000
                )

        instancia = classe_algo()
        resultado = instancia.ordenar(self.dados, key=func_chave, reverse=reverse, limite=limite)

        exibir_cabecalho_metricas(resultado, nome_criterio, ordem_str)

        itens_por_pagina = ler_inteiro_positivo(
            " Quantos registros deseja exibir por página?",
            minimo=5,
            maximo=100,
            padrao=15
        )
        navegar_paginacao(resultado.dados, tamanho_pagina=itens_por_pagina)

    # -----------------------------------------------------------------
    # Fluxo 2: Comparativo Geral no mesmo critério
    # -----------------------------------------------------------------

    def fluxo_comparativo_geral(self) -> None:
        total_disponivel = len(self.dados)

        print("\n" + "=" * 70)
        print(" COMPARATIVO GERAL DE PERFORMANCE DE TODOS OS ALGORITMOS ".center(70, "="))
        print("=" * 70)

        for k, (nome_legivel, _, _) in MENU_CRITERIOS.items():
            print(f"   {k}. {nome_legivel}")
        opc_crit = ler_opcao_valida(" Critério (1-5): ", list(MENU_CRITERIOS.keys()))
        nome_criterio, _, func_chave = MENU_CRITERIOS[opc_crit]

        print("\n Escolha a ORDEM:")
        print("   1. Crescente\n   2. Decrescente")
        opc_ordem = ler_opcao_valida(" Ordem (1-2): ", ["1", "2"])
        reverse = (opc_ordem == "2")
        ordem_str = "Decrescente" if reverse else "Crescente"

        print(f"\n Base total: {total_disponivel:,} registros.")
        limite = ler_inteiro_positivo(
            " Tamanho N para a comparação (Enter para base total)",
            minimo=50,
            maximo=total_disponivel,
            padrao=total_disponivel
        )

        linhas_tabela: List[Dict[str, Any]] = []
        algoritmos_instancias = [BubbleSort(), InsertionSort(), MergeSort(), QuickSort(), HeapSort()]

        for algo in algoritmos_instancias:
            print(f"  • Processando {algo.nome}...", end="", flush=True)
            res = algo.ordenar(self.dados, key=func_chave, reverse=reverse, limite=limite)
            print(f" concluído em {res.tempo_execucao_ms:.2f} ms")

            linhas_tabela.append({
                "algoritmo": res.algoritmo,
                "tamanho_n": res.tamanho_entrada,
                "criterio": nome_criterio,
                "ordem": ordem_str,
                "tempo_ms": round(res.tempo_execucao_ms, 3),
                "tempo_s": round(res.tempo_execucao_s, 6),
                "comparacoes": res.comparacoes,
                "trocas": res.trocas,
                "atribuicoes": res.atribuicoes,
            })

        largura = 96
        print("\n" + "=" * largura)
        titulo = f" TABELA COMPARATIVA DE PERFORMANCE (Critério: {nome_criterio} | N = {limite:,}) "
        print(titulo.center(largura, "="))
        print("=" * largura)
        print(
            f"{'Algoritmo':<18} | {'N':>6} | {'Tempo (ms)':>11} | {'Tempo (s)':>10} | "
            f"{'Comparações':>13} | {'Trocas':>11} | {'Atribuições':>12}"
        )
        print("-" * largura)

        for l in linhas_tabela:
            print(
                f"{l['algoritmo']:<18} | "
                f"{l['tamanho_n']:>6} | "
                f"{l['tempo_ms']:>11.3f} | "
                f"{l['tempo_s']:>10.4f} | "
                f"{l['comparacoes']:>13,} | "
                f"{l['trocas']:>11,} | "
                f"{l['atribuicoes']:>12,}".replace(",", ".")
            )
        print("=" * largura)

        exportar = ler_opcao_valida("\n Deseja exportar esta tabela comparativa para CSV? (s/n): ", ["s", "n"])
        if exportar == "s":
            pasta_padrao = Path(__file__).resolve().parent.parent.parent / "results" / "reports"
            pasta_padrao.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            caminho_csv = pasta_padrao / f"comparativo_algoritmos_{timestamp}.csv"
            caminho_salvo = exportar_tabela_comparativa_csv(linhas_tabela, caminho_csv)
            print(f" [✓] Tabela comparativa exportada com sucesso em:\n     {caminho_salvo}")

        input("\nPressione [Enter] para voltar ao menu principal...")

    # -----------------------------------------------------------------
    # Fluxo 3: Relatório Analítico de Dados (Bioma, Município, Mês/Ano)
    # -----------------------------------------------------------------

    def fluxo_relatorio_analitico(self) -> None:
        """Exibe o relatório de biomas, top 10 municípios e série mensal, gerando PNGs."""
        texto_relatorio = formatar_relatorio_analitico(self.dados)
        print("\n" + texto_relatorio)

        salvar_graficos = ler_opcao_valida(
            "\n Deseja gerar e salvar os 3 gráficos visuais em PNG? (s/n): ",
            ["s", "n"]
        )

        if salvar_graficos == "s":
            base_dir = Path(__file__).resolve().parent.parent.parent
            dir_charts = base_dir / "results" / "charts"
            dir_charts.mkdir(parents=True, exist_ok=True)

            print("\n>>> Gerando gráficos de alta resolução com Matplotlib...")
            f1 = gerar_grafico_biomas(self.dados, dir_charts / "focos_por_bioma.png")
            f2 = gerar_grafico_top10_municipios(self.dados, dir_charts / "top10_municipios.png")
            f3 = gerar_grafico_mensal(self.dados, dir_charts / "focos_por_mes_ano.png")

            print(" [✓] Gráficos gerados com sucesso:")
            print(f"     1. Biomas           : {f1}")
            print(f"     2. Top 10 Municípios: {f2}")
            print(f"     3. Série Mensal     : {f3}")

        input("\nPressione [Enter] para voltar ao menu principal...")

    # -----------------------------------------------------------------
    # Fluxo 4: Bateria de Benchmark (O(n²) vs O(n log n))
    # -----------------------------------------------------------------

    def fluxo_benchmark_complexidade(self) -> None:
        """Executa a bateria de benchmarks variando N (1k a 50k), salva CSV e gráficos PNG."""
        largura = 74
        print("\n" + "=" * largura)
        print(" BATERIA DE BENCHMARK EXPERIMENTAL [O(n²) vs O(n log n)] ".center(largura, "="))
        print("=" * largura)
        print(" Tamanhos de entrada a serem avaliados: 1.000, 5.000, 10.000, 25.000, 50.000")
        print(" Algoritmos avaliados:")
        print("  • O(n²)      : Bubble Sort, Insertion Sort")
        print("  • O(n log n) : Merge Sort, Quick Sort, Heap Sort")
        print("-" * largura)
        print(" [NOTA ACADÊMICA] Para N > 10.000, os algoritmos quadráticos utilizam")
        print(" projeção empírica calibrada, prevenindo travamentos de dezenas de minutos.")
        print("=" * largura)

        confirmar = ler_opcao_valida(" Deseja iniciar a bateria de benchmarks? (s/n): ", ["s", "n"])
        if confirmar != "s":
            return

        print("\n>>> Executando benchmarks...")
        resultados = executar_bateria_benchmark(
            self.dados,
            tamanhos=TAMANHOS_PADRAO,
            criterio_chave=chave_data_hora,
            nome_criterio="Data/Hora",
            reverse=False,
            callback_progresso=print
        )

        # Salva o arquivo CSV com todas as métricas
        base_dir = Path(__file__).resolve().parent.parent.parent
        dir_reports = base_dir / "results" / "reports"
        dir_charts = base_dir / "results" / "charts"
        dir_reports.mkdir(parents=True, exist_ok=True)
        dir_charts.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho_csv = dir_reports / f"benchmark_performance_{timestamp}.csv"
        salvar_resultados_benchmark_csv(resultados, caminho_csv)

        print("\n>>> Gerando gráficos comparativos de complexidade assintótica...")
        g_tempo = gerar_grafico_tempo_execucao(resultados, dir_charts / "grafico_tempo_execucao.png")
        g_comp = gerar_grafico_comparacoes(resultados, dir_charts / "grafico_comparacoes.png")
        g_painel = gerar_painel_performance_completo(resultados, dir_charts / "painel_comparativo_completo.png")

        print("\n" + "=" * largura)
        print(" [✓] BATERIA DE BENCHMARK CONCLUÍDA COM SUCESSO! ".center(largura, "="))
        print("=" * largura)
        print(f" • Métricas salvas em CSV : {caminho_csv}")
        print(f" • Gráfico de Tempo (PNG) : {g_tempo}")
        print(f" • Gráfico de Comp. (PNG) : {g_comp}")
        print(f" • Painel Completo (PNG)  : {g_painel}")
        print("=" * largura)

        input("\nPressione [Enter] para voltar ao menu principal...")


def iniciar_cli() -> None:
    app = AplicacaoCLI()
    app.menu_principal()


if __name__ == "__main__":
    iniciar_cli()
