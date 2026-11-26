"""
Gerador do Relatório Consolidado de Código-Fonte (relatorio_codigo.txt).

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Tuple

DIRETORIO_RAIZ = Path(__file__).resolve().parent

# Lista ordenada de arquivos que compõem o código-fonte do projeto
ARQUIVOS_PROJETO = [
    # Raiz
    "main.py",
    "app.py",
    "requirements.txt",
    # Módulo de Ingestão e Carga
    "src/__init__.py",
    "src/data_loader/__init__.py",
    "src/data_loader/loader.py",
    "src/data_loader/downloader.py",
    # Módulo de Critérios de Comparação
    "src/criteria/__init__.py",
    "src/criteria/keys.py",
    # Módulo de Métricas e Rastreamento
    "src/metrics/__init__.py",
    "src/metrics/tracker.py",
    "src/metrics/benchmark.py",
    # Módulo de Algoritmos de Ordenação Manuais
    "src/sorting/__init__.py",
    "src/sorting/base.py",
    "src/sorting/bubble_sort.py",
    "src/sorting/insertion_sort.py",
    "src/sorting/merge_sort.py",
    "src/sorting/quick_sort.py",
    "src/sorting/heap_sort.py",
    "src/sorting/demonstracao.py",
    # Módulo de Visualização e Gráficos
    "src/visualization/__init__.py",
    "src/visualization/analytics.py",
    "src/visualization/charts.py",
    # Módulo de Machine Learning
    "src/ml/__init__.py",
    "src/ml/predictor.py",
    # Módulo de Interface do Usuário (CLI, Dashboard e Exportação)
    "src/ui/__init__.py",
    "src/ui/cli.py",
    "src/ui/dashboard.py",
    "src/ui/exporter.py",
    # Suíte de Testes Automatizados
    "tests/__init__.py",
    "tests/test_data_loader.py",
    "tests/test_sorting.py",
    "tests/test_pytest_suite.py",
]


def gerar_relatorio_codigo(caminho_saida: Path) -> Tuple[int, int]:
    """
    Lê todos os arquivos do projeto e compila um único relatório de texto
    com cabeçalhos detalhados e numeração de linhas para cada arquivo.

    Retorna:
        (total_arquivos, total_linhas)
    """
    linhas_relatorio: List[str] = []
    largura = 88

    # Cabeçalho Geral do Relatório Acadêmico
    agora_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linhas_relatorio.extend([
        "=" * largura,
        " RELATÓRIO CONSOLIDADO DE CÓDIGO-FONTE COM NUMERAÇÃO DE LINHAS ".center(largura, "="),
        "=" * largura,
        f" Projeto  : Sistema para Análise de Performance de Algoritmos de Ordenação",
        f" Tema     : Focos de Incêndio Detectados por Satélite (INPE) - Rio Grande do Sul (2023-2024)",
        f" Curso    : Ciência da Computação | Disciplina: Estrutura de Dados",
        f" Gerado em: {agora_str}",
        "=" * largura,
        "",
        "ÍNDICE DE ARQUIVOS CONSOLIDADOS:",
        "-" * largura,
    ])

    # Primeiro passo: levanta estatísticas e monta índice
    total_linhas_geral = 0
    arquivos_validos = []

    for rel_path in ARQUIVOS_PROJETO:
        caminho_arq = DIRETORIO_RAIZ / rel_path
        if caminho_arq.exists():
            with open(caminho_arq, "r", encoding="utf-8", errors="replace") as f:
                qtd_linhas = len(f.readlines())
            total_linhas_geral += qtd_linhas
            arquivos_validos.append((rel_path, qtd_linhas))
            linhas_relatorio.append(f" • {rel_path:<52} : {qtd_linhas:>5} linhas")
        else:
            linhas_relatorio.append(f" • [NÃO ENCONTRADO] {rel_path}")

    linhas_relatorio.extend([
        "-" * largura,
        f" TOTAL DE ARQUIVOS : {len(arquivos_validos)}",
        f" TOTAL DE LINHAS   : {total_linhas_geral:,}".replace(",", "."),
        "=" * largura,
        "",
        "",
    ])

    # Segundo passo: anexa o código de cada arquivo com numeração de linhas
    for rel_path, _ in arquivos_validos:
        caminho_arq = DIRETORIO_RAIZ / rel_path
        with open(caminho_arq, "r", encoding="utf-8", errors="replace") as f:
            conteudo_linhas = f.readlines()

        linhas_relatorio.extend([
            "=" * largura,
            f" ARQUIVO: {rel_path} ".center(largura, "="),
            f" Caminho: {caminho_arq.resolve()} | Total de Linhas: {len(conteudo_linhas)}",
            "=" * largura,
        ])

        for num_linha, linha in enumerate(conteudo_linhas, start=1):
            texto = linha.rstrip("\r\n")
            linhas_relatorio.append(f"{num_linha:04d} | {texto}")

        linhas_relatorio.extend(["", ""])

    # Salva o arquivo consolidado
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho_saida, "w", encoding="utf-8") as f_out:
        f_out.write("\n".join(linhas_relatorio))

    return len(arquivos_validos), total_linhas_geral


if __name__ == "__main__":
    destino = DIRETORIO_RAIZ / "relatorio_codigo.txt"
    qtd_arqs, qtd_lins = gerar_relatorio_codigo(destino)
    print(f"\n[✓] Relatório gerado com sucesso em: {destino.resolve()}")
    print(f"    Total de arquivos : {qtd_arqs}")
    print(f"    Total de linhas   : {qtd_lins:,}".replace(",", "."))
