"""
Módulo de Carregamento e Tratamento de Dados de Queimadas (INPE).

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.

Responsabilidade:
- Ler os arquivos CSV brutos (ex: anos 2023 e 2024 do Rio Grande do Sul).
- Inspecionar e validar dinamicamente os cabeçalhos sem assumir nomes fixos.
- Tratar caracteres acentuados, espaços excedentes e valores nulos.
- Converter campos cronológicos para datetime nativo do Python (comparável).
- Estruturar os registros em listas de dicionários para consumo pelos algoritmos
  manuais de ordenação.
"""

from __future__ import annotations

import os
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


# =====================================================================
# Exceções Customizadas para Tratamento de Erros
# =====================================================================

class DataLoaderError(Exception):
    """Exceção base para erros ocorridos durante o carregamento de dados."""
    pass


class DataFileNotFoundError(DataLoaderError):
    """Lançada quando um arquivo CSV especificado não é encontrado."""
    pass


class EmptyDataError(DataLoaderError):
    """Lançada quando um arquivo CSV está vazio ou sem linhas de dados."""
    pass


class MissingColumnError(DataLoaderError):
    """Lançada quando uma coluna essencial não é encontrada no cabeçalho."""
    pass


class DataEncodingError(DataLoaderError):
    """Lançada quando nenhuma das codificações testadas consegue decodificar o arquivo."""
    pass


# =====================================================================
# Configurações de Mapeamento de Colunas (Insensível a variações do INPE)
# =====================================================================

# Lista de possíveis nomes para cada conceito nos arquivos do INPE
MAPA_CANDIDATOS: Dict[str, List[str]] = {
    "data_hora": [
        "data_pas",
        "data_hora_gmt",
        "data_hora",
        "data_hora_sat",
        "data",
        "datetime",
        "timestamp",
    ],
    "municipio": [
        "municipio",
        "município",
        "nm_municipio",
        "nome_municipio",
        "cidade",
    ],
    "bioma": [
        "bioma",
        "biomas",
        "nm_bioma",
        "nome_bioma",
        "biome",
    ],
    "lat": [
        "lat",
        "latitude",
    ],
    "lon": [
        "lon",
        "long",
        "longitude",
    ],
    "estado": [
        "estado",
        "uf",
        "sigla_uf",
    ],
    "pais": [
        "pais",
        "país",
    ],
    "id": [
        "id_bdq",
        "foco_id",
        "id",
    ],
    "frp": [
        "frp",
    ],
    "risco_fogo": [
        "risco_fogo",
        "risco",
    ],
}

# Colunas estritamente obrigatórias para o funcionamento do sistema
CONCEITOS_OBRIGATORIOS = ["data_hora", "municipio", "bioma"]

# Encodings a serem testados em ordem de preferência
ENCODINGS_SUPORTADOS = ["utf-8", "utf-8-sig", "latin1", "iso-8859-1", "cp1252"]


# =====================================================================
# Funções Auxiliares de Tratamento Textual e Validação
# =====================================================================

def normalizar_identificador(texto: str) -> str:
    """
    Normaliza um nome de coluna removendo espaços, acentos e convertendo para minúsculas.

    Exemplo:
        ' Município ' -> 'municipio'
        'DATA_HORA_GMT' -> 'data_hora_gmt'
    """
    if not isinstance(texto, str):
        return ""
    texto_limpo = texto.strip().lower()
    # Remove acentos
    texto_sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto_limpo)
        if unicodedata.category(c) != "Mn"
    )
    return texto_sem_acento


def limpar_texto(valor: Any) -> str:
    """
    Trata textos (como nomes de municípios e biomas):
    - Converte para string;
    - Remove espaços no início e final;
    - Substitui múltiplos espaços internos por um único espaço;
    - Preserva caracteres acentuados legítimos (ex: 'Bagé', 'Mata Atlântica').
    """
    if valor is None or pd.isna(valor):
        return ""
    texto = str(valor).strip()
    # Reduz espaços múltiplos no interior da string para um único espaço
    texto = re.sub(r"\s+", " ", texto)
    return texto


def identificar_colunas(colunas_reais: List[str], caminho_origem: str = "") -> Dict[str, str]:
    """
    Analisa dinamicamente o cabeçalho do CSV e mapeia quais colunas reais
    correspondem aos conceitos necessários.

    Parâmetros:
        colunas_reais: Lista com os nomes das colunas lidos do arquivo.
        caminho_origem: Caminho do arquivo (para contextualização em erros).

    Retorna:
        Dicionário mapeando {conceito_padrao: nome_coluna_real_no_csv}.

    Lança:
        MissingColumnError: Se alguma coluna obrigatória não for encontrada.
    """
    mapa_descoberto: Dict[str, str] = {}
    colunas_normalizadas = {normalizar_identificador(c): c for c in colunas_reais}

    for conceito, candidatos in MAPA_CANDIDATOS.items():
        for candidato in candidatos:
            candidato_norm = normalizar_identificador(candidato)
            if candidato_norm in colunas_normalizadas:
                coluna_original = colunas_normalizadas[candidato_norm]
                mapa_descoberto[conceito] = coluna_original
                break

    # Validação de conceitos obrigatórios
    colunas_faltantes = [
        c for c in CONCEITOS_OBRIGATORIOS if c not in mapa_descoberto
    ]

    if colunas_faltantes:
        detalhes = []
        for c in colunas_faltantes:
            candidatos_esperados = ", ".join(f"'{opt}'" for opt in MAPA_CANDIDATOS[c])
            detalhes.append(f" - Campo '{c}': esperava-se um de [{candidatos_esperados}]")

        msg = (
            f"Falha na validação do cabeçalho do arquivo '{caminho_origem}'.\n"
            f"Colunas obrigatórias ausentes:\n" + "\n".join(detalhes) + "\n"
            f"Colunas encontradas no arquivo: {colunas_reais}"
        )
        raise MissingColumnError(msg)

    return mapa_descoberto


# =====================================================================
# Leitura e Limpeza de Arquivo Individual
# =====================================================================

def carregar_arquivo_csv(caminho: str | Path) -> List[Dict[str, Any]]:
    """
    Lê um único arquivo CSV, valida cabeçalho, limpa e converte os dados para
    uma lista de dicionários com tipos nativos do Python.

    Parâmetros:
        caminho: Caminho do arquivo CSV a ser carregado.

    Retorna:
        Lista de dicionários representando cada registro limpo e validado.

    Lança:
        DataFileNotFoundError: Se o arquivo não existir.
        EmptyDataError: Se o arquivo for vazio.
        MissingColumnError: Se faltar alguma coluna obrigatória.
        DataEncodingError: Se não for possível ler a codificação.
    """
    caminho_path = Path(caminho)

    # 1. Validação de existência do arquivo
    if not caminho_path.exists():
        raise DataFileNotFoundError(
            f"Arquivo não encontrado: '{caminho_path.resolve()}'. "
            f"Verifique se o caminho informado está correto."
        )

    # 2. Validação de tamanho físico
    if caminho_path.stat().st_size == 0:
        raise EmptyDataError(
            f"O arquivo '{caminho_path.name}' está completamente vazio (0 bytes)."
        )

    # 3. Tentativas de leitura com encodings suportados
    df: Optional[pd.DataFrame] = None
    erro_codificacao: Optional[Exception] = None

    for enc in ENCODINGS_SUPORTADOS:
        try:
            # Pandas é utilizado EXCLUSIVAMENTE para a leitura e parsing inicial do CSV
            df_temp = pd.read_csv(
                caminho_path,
                encoding=enc,
                sep=None,          # Detecta automaticamente vírgula ou ponto-e-vírgula
                engine="python",   # Permite flexibilidade de separador e tratamento de whitespaces
                skipinitialspace=True,
            )
            df = df_temp
            break
        except UnicodeDecodeError as exc:
            erro_codificacao = exc
            continue
        except pd.errors.EmptyDataError:
            raise EmptyDataError(
                f"O arquivo '{caminho_path.name}' não contém registros ou dados tabulares legíveis."
            )

    if df is None:
        raise DataEncodingError(
            f"Não foi possível decodificar o arquivo '{caminho_path.name}'. "
            f"Encodings testados: {ENCODINGS_SUPORTADOS}. Erro original: {erro_codificacao}"
        )

    if df.empty:
        raise EmptyDataError(
            f"O arquivo '{caminho_path.name}' contém apenas o cabeçalho, sem linhas de dados."
        )

    # Limpeza dos nomes de colunas lidos (remove espaços ao redor dos nomes)
    df.columns = [c.strip() if isinstance(c, str) else str(c) for c in df.columns]

    # 4. Mapeamento e validação do cabeçalho
    mapa = identificar_colunas(list(df.columns), str(caminho_path.name))

    col_data_real = mapa["data_hora"]
    col_muni_real = mapa["municipio"]
    col_biom_real = mapa["bioma"]

    # 5. Tratamento de nulos nas colunas essenciais
    df = df.dropna(subset=[col_data_real, col_muni_real, col_biom_real]).copy()

    # 6. Conversão de data_hora para tipo comparável nativo (datetime)
    df["__data_hora_convertida__"] = pd.to_datetime(
        df[col_data_real],
        errors="coerce",
        dayfirst=False  # Padrão ISO YYYY-MM-DD comum no INPE
    )

    # Remove registros onde a data/hora era inválida
    df = df.dropna(subset=["__data_hora_convertida__"]).copy()

    # 7. Tratamento de strings (município, bioma, estado, país)
    df[col_muni_real] = df[col_muni_real].apply(limpar_texto)
    df[col_biom_real] = df[col_biom_real].apply(limpar_texto)

    # Remove registros onde após o strip o município ou bioma ficou vazio
    df = df[(df[col_muni_real] != "") & (df[col_biom_real] != "")].copy()

    # 8. Extração e construção da lista de dicionários com tipagem nativa
    registros: List[Dict[str, Any]] = []
    nome_arquivo = caminho_path.name

    for _, row in df.iterrows():
        # Converte Timestamp do pandas para datetime nativo do Python
        data_dt: datetime = row["__data_hora_convertida__"].to_pydatetime()

        registro: Dict[str, Any] = {
            "data_hora": data_dt,
            "municipio": row[col_muni_real],
            "bioma": row[col_biom_real],
            "arquivo_origem": nome_arquivo,
        }

        # Campos opcionais se existirem no cabeçalho
        if "lat" in mapa:
            try:
                registro["lat"] = float(row[mapa["lat"]])
            except (ValueError, TypeError):
                registro["lat"] = None

        if "lon" in mapa:
            try:
                registro["lon"] = float(row[mapa["lon"]])
            except (ValueError, TypeError):
                registro["lon"] = None

        if "estado" in mapa:
            registro["estado"] = limpar_texto(row[mapa["estado"]])

        if "pais" in mapa:
            registro["pais"] = limpar_texto(row[mapa["pais"]])

        if "id" in mapa:
            valor_id = row[mapa["id"]]
            registro["id"] = str(valor_id).strip() if pd.notna(valor_id) else None

        if "frp" in mapa:
            try:
                registro["frp"] = float(row[mapa["frp"]])
            except (ValueError, TypeError):
                registro["frp"] = None

        if "risco_fogo" in mapa:
            try:
                registro["risco_fogo"] = float(row[mapa["risco_fogo"]])
            except (ValueError, TypeError):
                registro["risco_fogo"] = None

        registros.append(registro)

    return registros


# =====================================================================
# Função Principal de Carga e Concatenação dos Dados
# =====================================================================

def carregar_dados_queimadas(caminhos_arquivos: List[str | Path]) -> List[Dict[str, Any]]:
    """
    Carrega múltiplos arquivos CSV de focos de queimada e os unifica em uma
    única lista estruturada de registros.

    Parâmetros:
        caminhos_arquivos: Lista de caminhos para os arquivos CSV (ex: 2023 e 2024).

    Retorna:
        Lista consolidada de dicionários, pronta para manipulação e ordenação manual.

    Lança:
        DataLoaderError ou derivadas se houver falha de arquivo, cabeçalho ou dados.
    """
    if not caminhos_arquivos:
        raise ValueError("A lista de caminhos de arquivos para carregamento não pode ser vazia.")

    base_unificada: List[Dict[str, Any]] = []

    for caminho in caminhos_arquivos:
        registros_arquivo = carregar_arquivo_csv(caminho)
        base_unificada.extend(registros_arquivo)

    return base_unificada


# =====================================================================
# Funções de Sumarização e Relatório dos Dados
# =====================================================================

def gerar_resumo_base(registros: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calcula estatísticas descritivas sobre a base carregada:
    - Total de registros;
    - Período cronológico coberto (data mínima e máxima);
    - Quantidade de municípios distintos;
    - Quantidade e lista de biomas distintos;
    - Total de registros por ano;
    - Top 5 municípios com maior número de focos.

    Parâmetros:
        registros: Lista de dicionários carregada.

    Retorna:
        Dicionário com os indicadores estatísticos.
    """
    if not registros:
        return {
            "total_registros": 0,
            "periodo_inicio": None,
            "periodo_fim": None,
            "qtd_municipios_distintos": 0,
            "qtd_biomas_distintos": 0,
            "biomas": [],
            "contagem_por_ano": {},
            "top_municipios": [],
        }

    total = len(registros)
    data_min = registros[0]["data_hora"]
    data_max = registros[0]["data_hora"]

    contagem_municipios: Dict[str, int] = {}
    contagem_biomas: Dict[str, int] = {}
    contagem_anos: Dict[int, int] = {}

    for reg in registros:
        dt: datetime = reg["data_hora"]
        if dt < data_min:
            data_min = dt
        if dt > data_max:
            data_max = dt

        ano = dt.year
        contagem_anos[ano] = contagem_anos.get(ano, 0) + 1

        muni = reg["municipio"]
        contagem_municipios[muni] = contagem_municipios.get(muni, 0) + 1

        bioma = reg["bioma"]
        contagem_biomas[bioma] = contagem_biomas.get(bioma, 0) + 1

    # Ordena top 5 municípios manualmente via itens de tupla
    top_municipios = sorted(
        contagem_municipios.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    return {
        "total_registros": total,
        "periodo_inicio": data_min,
        "periodo_fim": data_max,
        "qtd_municipios_distintos": len(contagem_municipios),
        "qtd_biomas_distintos": len(contagem_biomas),
        "biomas": sorted(list(contagem_biomas.keys())),
        "distribuicao_biomas": contagem_biomas,
        "contagem_por_ano": contagem_anos,
        "top_municipios": top_municipios,
    }


def exibir_resumo_base(registros: List[Dict[str, Any]]) -> None:
    """
    Exibe no terminal um relatório elegante e formatado do resumo da base de dados.
    """
    resumo = gerar_resumo_base(registros)

    largura = 68
    print("=" * largura)
    print(" RESUMO DA BASE DE DADOS DE FOCOS DE INCÊNDIO (INPE - RS) ".center(largura, "="))
    print("=" * largura)

    if resumo["total_registros"] == 0:
        print(" A base de dados está vazia.")
        print("=" * largura)
        return

    data_inicio_str = resumo["periodo_inicio"].strftime("%d/%m/%Y %H:%M:%S")
    data_fim_str = resumo["periodo_fim"].strftime("%d/%m/%Y %H:%M:%S")

    print(f" • Total de registros carregados : {resumo['total_registros']:,}".replace(",", "."))
    print(f" • Período coberto               : {data_inicio_str} até {data_fim_str}")
    print(f" • Quantidade de municípios      : {resumo['qtd_municipios_distintos']}")
    print(f" • Quantidade de biomas          : {resumo['qtd_biomas_distintos']} ({', '.join(resumo['biomas'])})")

    print("\n [ Distribuição por Ano ]")
    for ano in sorted(resumo["contagem_por_ano"].keys()):
        qtd = resumo["contagem_por_ano"][ano]
        pct = (qtd / resumo["total_registros"]) * 100
        print(f"   - {ano}: {qtd:,} focos ({pct:.1f}%)".replace(",", "."))

    print("\n [ Distribuição por Bioma ]")
    for bioma, qtd in resumo["distribuicao_biomas"].items():
        pct = (qtd / resumo["total_registros"]) * 100
        print(f"   - {bioma}: {qtd:,} focos ({pct:.1f}%)".replace(",", "."))

    print("\n [ Top 5 Municípios com Mais Focos ]")
    for rank, (muni, qtd) in enumerate(resumo["top_municipios"], start=1):
        print(f"   {rank}. {muni}: {qtd} ocorrências")

    print("=" * largura)


# =====================================================================
# Bloco de Exemplo de Uso
# =====================================================================

if __name__ == "__main__":
    # Caminhos padrões para os arquivos do Rio Grande do Sul (2023 e 2024)
    diretorio_atual = Path(__file__).resolve().parent.parent.parent
    arquivo_2023 = diretorio_atual / "data" / "raw" / "focos_br_rs_ref_2023.csv"
    arquivo_2024 = diretorio_atual / "data" / "raw" / "focos_br_rs_ref_2024.csv"

    print("\n>>> Iniciando teste do módulo de carregamento e tratamento...\n")

    try:
        # Carrega e unifica os dados de 2023 e 2024
        dados_focos = carregar_dados_queimadas([arquivo_2023, arquivo_2024])

        # Exibe o resumo estatístico detalhado
        exibir_resumo_base(dados_focos)

        # Mostra amostra dos primeiros registros estruturados
        print("\n [ Amostra dos 2 primeiros registros estruturados ]:")
        for idx, registro in enumerate(dados_focos[:2], start=1):
            print(f"\n Registro #{idx}:")
            for chave, valor in registro.items():
                print(f"   - {chave}: {valor} ({type(valor).__name__})")

        print("\n>>> Carregamento e tratamento concluídos com sucesso!")

    except DataLoaderError as erro:
        print(f"\n[ERRO DE CARREGAMENTO] {erro}")
    except Exception as erro_inesperado:
        print(f"\n[ERRO INESPERADO] {erro_inesperado}")
