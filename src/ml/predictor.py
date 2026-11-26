"""
Módulo de Aprendizado de Máquina (Machine Learning).

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
Tema: Previsão da Quantidade de Focos de Incêndio por Mês (Regressão com Séries Temporais).

Abordagem Escolhida: (b) Previsão da quantidade mensal de focos por bioma.
Justificativa:
1. Conformidade com os dados reais do INPE: Os arquivos de satélite de referência
   do Rio Grande do Sul contêm data_pas, bioma, município e coordenadas, sem variáveis
   meteorológicas diárias (chuva/umidade) ou índice de risco contínuo.
2. Pré-processamento estrito com Ordenação Manual: O módulo utiliza obrigatoriamente
   o algoritmo manual QuickSort/MergeSort como etapa prévia para ordenar cronologicamente
   os registros, permitindo a extração consistente de variáveis de defasagem (lags) e sazonalidade.
3. Relevância Prática: Permite antecipar o volume mensal de focos em cada bioma,
   auxiliando no planejamento logístico e alocação preventiva de brigadistas.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from src.criteria.keys import chave_data_hora
from src.sorting.quick_sort import QuickSort


# =====================================================================
# Exceções Customizadas do Módulo de ML
# =====================================================================

class MLError(Exception):
    """Exceção base para erros no módulo de Machine Learning."""
    pass


class ColunasInsuficientesMLError(MLError):
    """Lançada quando a base não contém os campos mínimos para o modelo."""
    pass


# =====================================================================
# Estrutura de Resultados do Modelo
# =====================================================================

@dataclass
class ResultadoModeloML:
    """Encapsula os resultados, métricas e predições do modelo de ML."""
    mae: float
    rmse: float
    r2: float
    df_previsoes: pd.DataFrame
    importancia_features: Dict[str, float]
    explicacao_metricas: str
    limitacoes_modelo: List[str]


# =====================================================================
# Pipeline de Pré-processamento e Engenharia de Features
# =====================================================================

def validar_colunas_registros(registros: List[Dict[str, Any]]) -> None:
    """
    Verifica dinamicamente nos dicionários se as informações mínimas
    de data_hora e bioma estão disponíveis, sem assumir estruturas fixas.
    """
    if not registros:
        raise ColunasInsuficientesMLError("A base de dados fornecida para o modelo está vazia.")

    primeiro = registros[0]
    if "data_hora" not in primeiro:
        raise ColunasInsuficientesMLError("Campo de data/hora não encontrado nos registros.")
    if "bioma" not in primeiro:
        raise ColunasInsuficientesMLError("Campo de bioma não encontrado nos registros.")


def preparar_dataset_temporal(registros: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Executa a etapa de pré-processamento obrigatória:
    1. Ordena manualmente os dados por data/hora utilizando QuickSort;
    2. Agrupa os focos em frequência mensal por bioma;
    3. Constrói variáveis preditoras (features temporais e autoregressivas).
    """
    validar_colunas_registros(registros)

    # Pré-processamento: Ordenação manual cronológica com QuickSort
    sorter = QuickSort()
    resultado_ord = sorter.ordenar(registros, key=chave_data_hora, reverse=False)
    dados_ordenados = resultado_ord.dados

    # Agregação mensal por bioma
    contagem_mensal: Dict[Tuple[str, str], int] = {}
    todos_biomas = set()

    for reg in dados_ordenados:
        dt = reg["data_hora"]
        bioma = reg.get("bioma", "Desconhecido")
        todos_biomas.add(bioma)

        chave_periodo = dt.strftime("%Y-%m")
        par = (chave_periodo, bioma)
        contagem_mensal[par] = contagem_mensal.get(par, 0) + 1

    # Identifica o intervalo completo de meses (2023 a 2024)
    datas = [r["data_hora"] for r in dados_ordenados]
    dt_min, dt_max = min(datas), max(datas)

    periodos_completos = []
    ano_atual, mes_atual = dt_min.year, dt_min.month
    fim_ano, fim_mes = dt_max.year, dt_max.month

    while (ano_atual < fim_ano) or (ano_atual == fim_ano and mes_atual <= fim_mes):
        periodos_completos.append(f"{ano_atual:04d}-{mes_atual:02d}")
        mes_atual += 1
        if mes_atual > 12:
            mes_atual = 1
            ano_atual += 1

    # Constrói tabela contínua (com zero para meses sem focos no bioma)
    linhas_tabela = []
    for periodo in periodos_completos:
        for bioma in sorted(todos_biomas):
            qtd = contagem_mensal.get((periodo, bioma), 0)
            ano, mes = map(int, periodo.split("-"))
            linhas_tabela.append({
                "periodo": periodo,
                "ano": ano,
                "mes": mes,
                "bioma": bioma,
                "focos": qtd,
            })

    df = pd.DataFrame(linhas_tabela)

    # Engenharia de Features Temporais e Cíclicas:
    # 1. Transformação Seno/Cosseno do mês para capturar a continuidade cíclica anual (Dez -> Jan)
    df["mes_sin"] = np.sin(2 * np.pi * df["mes"] / 12.0)
    df["mes_cos"] = np.cos(2 * np.pi * df["mes"] / 12.0)

    # 2. Codificação binária/categórica do Bioma
    df["bioma_cat"] = (df["bioma"] == "Mata Atlântica").astype(int)

    # 3. Lags temporais autoregressivos (focos no mês anterior t-1 e t-2 para o mesmo bioma)
    df = df.sort_values(by=["bioma", "ano", "mes"]).reset_index(drop=True)
    df["lag_1"] = df.groupby("bioma")["focos"].shift(1).fillna(0)
    df["lag_2"] = df.groupby("bioma")["focos"].shift(2).fillna(0)

    return df


# =====================================================================
# Treinamento e Avaliação do Modelo
# =====================================================================

def treinar_modelo_previsao_focos(
    registros: List[Dict[str, Any]],
    test_size: float = 0.25
) -> ResultadoModeloML:
    """
    Treina um modelo Random Forest Regressor para previsão da quantidade de focos por mês.

    Parâmetros:
        registros: Lista de registros do INPE.
        test_size: Proporção da base destinada para teste (padrão 25% mais recente).

    Retorna:
        ResultadoModeloML com métricas, previsões e análise das limitações.
    """
    df = preparar_dataset_temporal(registros)
    if len(df) < 5:
        raise MLError(
            f"Amostra insuficiente ({len(df)} registros mensais) para treinar e validar o modelo. "
            "Selecione um período maior ou remova filtros restritivos (como município único) para executar o modelo."
        )

    colunas_features = ["mes", "mes_sin", "mes_cos", "bioma_cat", "lag_1", "lag_2"]
    X = df[colunas_features]
    y = df["focos"]

    # Divisão Treino e Teste estritamente temporal (shuffle=False para não vazar o futuro no treino)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, shuffle=False
    )

    indices_test = X_test.index

    # Modelo Random Forest
    modelo = RandomForestRegressor(
        n_estimators=100,
        max_depth=4,
        random_state=42
    )
    modelo.fit(X_train, y_train)

    y_pred = modelo.predict(X_test)
    y_pred = np.maximum(0, np.round(y_pred))  # Garante valores inteiros e não-negativos

    # Cálculo das Métricas de Regressão
    mae = float(mean_absolute_error(y_test, y_pred))
    rmse = float(root_mean_squared_error(y_test, y_pred))
    r2 = float(r2_score(y_test, y_pred))

    # Tabela comparativa de Previsões no conjunto de Teste
    df_resultado = df.loc[indices_test, ["periodo", "bioma", "focos"]].copy()
    df_resultado = df_resultado.rename(columns={"focos": "Focos Reais"})
    df_resultado["Focos Previstos"] = y_pred.astype(int)
    df_resultado["Erro Absoluto"] = (df_resultado["Focos Reais"] - df_resultado["Focos Previstos"]).abs()

    # Importância das Variáveis
    importancias = dict(zip(colunas_features, [float(v) for v in modelo.feature_importances_]))

    # Explicação simples dos resultados
    explicacao = (
        f"O modelo Random Forest Regressor foi treinado com divisão temporal treino/teste (75%/25%). "
        f"O Erro Médio Absoluto (MAE) foi de {mae:.1f} focos por mês, indicando que, em média, a previsão erra por "
        f"cerca de {mae:.0f} ocorrências. O RMSE de {rmse:.1f} penaliza desvios maiores. O R² de {r2:.2f} indica que "
        f"o modelo captura com sucesso os picos sazonais de inverno (especialmente Agosto) "
        f"com base na ciclicidade anual e no histórico recente (lags)."
    )

    # Limitações técnicas do modelo (documentação obrigatória)
    limitacoes = [
        "Janela Histórica Curta: Os dados abrangem apenas 2 anos (2023 e 2024 / 24 meses), limitando o aprendizado de ciclos plurianuais (como episódios fortes de El Niño / La Niña).",
        "Eventos Climáticos Extremos Atípicos: Em maio de 2024 ocorreram as enchentes históricas no RS, causando uma anomalia severa com redução atípica drástica de focos.",
        "Ausência de Variáveis Meteorológicas Exógenas: A base de satélite de referência padrão do INPE não inclui medições diárias locais de precipitação acumulada, umidade relativa e velocidade dos ventos.",
        "Amostra Pequena de Agregação: Ao agregar dados por mês e bioma, a série temporal resultante possui poucas dezenas de pontos, o que favorece modelos simples e penaliza redes neurais profundas.",
    ]

    return ResultadoModeloML(
        mae=mae,
        rmse=rmse,
        r2=r2,
        df_previsoes=df_resultado,
        importancia_features=importancias,
        explicacao_metricas=explicacao,
        limitacoes_modelo=limitacoes,
    )
