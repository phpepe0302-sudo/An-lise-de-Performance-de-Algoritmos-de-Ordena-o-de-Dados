"""
Painel de Visualização Interativo e Dashboard Analítico com Streamlit.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
Tema: Focos de Queimadas no Rio Grande do Sul (INPE 2023 - 2024).

Como executar:
    streamlit run app.py
    ou
    python -m streamlit run app.py
"""

from __future__ import annotations

import sys
from datetime import datetime, date
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

# Garante que a raiz do projeto esteja no sys.path
DIRETORIO_RAIZ = Path(__file__).resolve().parent.parent.parent
if str(DIRETORIO_RAIZ) not in sys.path:
    sys.path.insert(0, str(DIRETORIO_RAIZ))

from src.criteria import (
    chave_data_hora,
    chave_municipio,
    chave_bioma,
    chave_latitude,
    chave_longitude,
)
from src.data_loader import carregar_dados_queimadas
from src.metrics.tracker import ResultadoOrdenacao
from src.sorting import (
    BubbleSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
)
from src.visualization.analytics import calcular_estatisticas_detalhadas
from src.ml.predictor import treinar_modelo_previsao_focos


# =====================================================================
# Configuração da Página do Streamlit
# =====================================================================

st.set_page_config(
    page_title="Performance de Ordenação - Queimadas RS",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================================
# Carregamento com Cache dos Dados
# =====================================================================

@st.cache_data(show_spinner=False)
def carregar_dados_base() -> List[Dict[str, Any]]:
    """Carrega e trata a base de dados de 2023 e 2024 do INPE utilizando cache."""
    p2023 = DIRETORIO_RAIZ / "data" / "raw" / "focos_br_rs_ref_2023.csv"
    p2024 = DIRETORIO_RAIZ / "data" / "raw" / "focos_br_rs_ref_2024.csv"
    return carregar_dados_queimadas([p2023, p2024])


# =====================================================================
# Mapeamentos de Critérios e Algoritmos
# =====================================================================

MAPA_CRITERIOS = {
    "Data e Hora (cronológica)": ("data_hora", chave_data_hora),
    "Município (alfabética)": ("municipio", chave_municipio),
    "Bioma (alfabética)": ("bioma", chave_bioma),
    "Latitude (geográfica)": ("latitude", chave_latitude),
    "Longitude (geográfica)": ("longitude", chave_longitude),
}

MAPA_ALGORITMOS = {
    "Quick Sort [O(n log n)]": ("Quick Sort", QuickSort),
    "Merge Sort [O(n log n)]": ("Merge Sort", MergeSort),
    "Heap Sort [O(n log n)]": ("Heap Sort", HeapSort),
    "Insertion Sort [O(n²)]": ("Insertion Sort", InsertionSort),
    "Bubble Sort [O(n²)]": ("Bubble Sort", BubbleSort),
}


# =====================================================================
# Aplicação Principal
# =====================================================================

def main():
    st.title("🔥 Análise de Performance de Algoritmos de Ordenação")
    st.markdown(
        "**Trabalho Acadêmico de Estrutura de Dados (Ciência da Computação)**  \n"
        "Aplicação sobre dados reais de focos de incêndio detectados por satélite (INPE) no Rio Grande do Sul (2023 - 2024)."
    )

    # Estilos customizados para exibição de KPIs sem truncamento
    st.markdown(
        """
        <style>
        [data-testid="stMetricValue"] {
            font-size: 1.5rem !important;
            white-space: nowrap !important;
            overflow: visible !important;
            text-overflow: unset !important;
        }
        [data-testid="stMetricLabel"] {
            font-size: 0.92rem !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Carrega dados
    try:
        dados_completos = carregar_dados_base()
    except Exception as exc:
        st.error(f"Erro ao carregar os dados dos CSVs: {exc}")
        st.stop()

    if not dados_completos:
        st.warning("A base de dados carregada está vazia.")
        st.stop()

    # =================================================================
    # Barra Lateral: Filtros e Configuração
    # =================================================================
    st.sidebar.header("⚙️ Configurações & Filtros")

    # 1. Filtro por Período
    datas_existentes = [r["data_hora"].date() for r in dados_completos if isinstance(r.get("data_hora"), datetime)]
    min_date = min(datas_existentes) if datas_existentes else date(2023, 1, 1)
    max_date = max(datas_existentes) if datas_existentes else date(2024, 12, 31)

    st.sidebar.subheader("📅 Filtro Temporal")
    intervalo_datas = st.sidebar.date_input(
        "Selecione o período:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(intervalo_datas, (tuple, list)) and len(intervalo_datas) == 2:
        dt_inicio, dt_fim = intervalo_datas
    else:
        dt_inicio, dt_fim = min_date, max_date

    # 2. Filtro por Bioma
    todos_biomas = sorted(list({r["bioma"] for r in dados_completos if r.get("bioma")}))
    biomas_selecionados = st.sidebar.multiselect(
        "Biomas:",
        options=todos_biomas,
        default=todos_biomas,
    )

    # 3. Filtro por Município
    todos_municipios = sorted(list({r["municipio"] for r in dados_completos if r.get("municipio")}))
    municipios_selecionados = st.sidebar.multiselect(
        "Municípios específicos (vazio = todos):",
        options=todos_municipios,
        default=[],
        placeholder="Selecione um ou mais municípios",
    )

    # Aplicação dos Filtros sobre a base original
    dados_filtrados = []
    for reg in dados_completos:
        dt_reg = reg["data_hora"].date() if isinstance(reg.get("data_hora"), datetime) else None
        if dt_reg and (dt_reg < dt_inicio or dt_reg > dt_fim):
            continue
        if biomas_selecionados and reg.get("bioma") not in biomas_selecionados:
            continue
        if municipios_selecionados and reg.get("municipio") not in municipios_selecionados:
            continue
        dados_filtrados.append(reg)

    total_filtrados = len(dados_filtrados)
    total_original = len(dados_completos)
    st.sidebar.info(f"**Registros selecionados:** {total_filtrados:,} de {total_original:,}".replace(",", "."))

    if total_filtrados == 0:
        st.warning("Nenhum registro encontrado para os filtros selecionados. Ajuste os filtros na barra lateral.")
        st.stop()

    # -----------------------------------------------------------------
    # Seção de Ordenação na Barra Lateral
    # -----------------------------------------------------------------
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔢 Parâmetros de Ordenação")

    criterio_escolhido = st.sidebar.selectbox("Critério:", list(MAPA_CRITERIOS.keys()), index=0)
    id_criterio, func_chave = MAPA_CRITERIOS[criterio_escolhido]

    ordem_escolhida = st.sidebar.radio("Ordem:", ["Crescente (A-Z / Antigo -> Novo)", "Decrescente (Z-A / Novo -> Antigo)"])
    reverse = (ordem_escolhida.startswith("Decrescente"))

    modo_execucao = st.sidebar.radio(
        "Modo de Execução:",
        ["Algoritmo Específico", "Comparar Todos os Algoritmos"]
    )

    algo_selecionado = None
    if modo_execucao == "Algoritmo Específico":
        algo_selecionado = st.sidebar.selectbox("Algoritmo:", list(MAPA_ALGORITMOS.keys()), index=0)

    # Limite de registros (amostra para ordenação)
    if total_filtrados <= 1:
        limite_amostra = total_filtrados
        st.sidebar.caption(f"Tamanho da amostra (N): **{total_filtrados}** (registro único)")
    else:
        min_amostra = 1 if total_filtrados <= 50 else 50
        max_amostra = total_filtrados
        passo_amostra = 1 if total_filtrados <= 100 else (10 if total_filtrados <= 1000 else 50)
        if (max_amostra - min_amostra) < passo_amostra:
            passo_amostra = 1

        limite_amostra = st.sidebar.slider(
            "Tamanho da amostra (N):",
            min_value=min_amostra,
            max_value=max_amostra,
            value=max_amostra,
            step=passo_amostra,
            help="Permite reduzir o tamanho da entrada para testar algoritmos quadráticos sem lentidão."
        )

    # Alerta visual se algoritmo quadrático for selecionado com amostra grande
    if modo_execucao == "Algoritmo Específico" and algo_selecionado and "O(n²)" in algo_selecionado and limite_amostra > 1500:
        st.sidebar.warning("⚠️ Algoritmos O(n²) como Bubble Sort podem demorar vários segundos para N > 1.500.")

    # =================================================================
    # Execução da Ordenação e Métricas
    # =================================================================
    amostra_para_ordenar = dados_filtrados[:limite_amostra]

    if modo_execucao == "Algoritmo Específico" and algo_selecionado:
        nome_algo, classe_algo = MAPA_ALGORITMOS[algo_selecionado]
        instancia = classe_algo()

        # Executa ordenação
        resultado = instancia.ordenar(amostra_para_ordenar, key=func_chave, reverse=reverse)

        # Exibição dos Cartões de Métricas (KPIs)
        st.subheader(f"⚡ Métricas de Execução: {nome_algo}")

        # Formatação inteligente do tempo para legibilidade imediata sem truncamento (...)
        if resultado.tempo_execucao_s >= 1.0:
            tempo_texto = f"{resultado.tempo_execucao_s:.3f} s"
        elif resultado.tempo_execucao_ms >= 1.0:
            tempo_texto = f"{resultado.tempo_execucao_ms:.2f} ms"
        else:
            tempo_texto = f"{resultado.tempo_execucao_ms:.3f} ms"

        c1, c2, c3, c4 = st.columns(4)
        c1.metric(
            "⏱️ Tempo de Execução",
            tempo_texto,
            help=f"Tempo exato: {resultado.tempo_execucao_s:.6f} s ({resultado.tempo_execucao_ms:.2f} ms)"
        )
        c2.metric("🔍 Comparações", f"{resultado.comparacoes:,}".replace(",", "."))
        c3.metric("🔄 Trocas (swaps)", f"{resultado.trocas:,}".replace(",", "."))
        c4.metric("📝 Atribuições", f"{resultado.atribuicoes:,}".replace(",", "."))

        # Tabela com Paginação
        st.markdown("### 📋 Tabela de Dados Ordenados")
        col_pag1, col_pag2, col_pag3 = st.columns([2, 2, 3])
        itens_por_pagina = col_pag1.selectbox("Registros por página:", [10, 15, 25, 50, 100], index=1)
        total_paginas = max(1, (len(resultado.dados) + itens_por_pagina - 1) // itens_por_pagina)
        if total_paginas > 1:
            pagina_atual = col_pag2.number_input("Página:", min_value=1, max_value=total_paginas, value=1, step=1)
        else:
            pagina_atual = 1
            col_pag2.caption("Página: **1 de 1**")

        inicio_idx = (pagina_atual - 1) * itens_por_pagina
        fim_idx = min(inicio_idx + itens_por_pagina, len(resultado.dados))
        fatia_pagina = resultado.dados[inicio_idx:fim_idx]

        # Monta DataFrame para exibição elegante no Streamlit
        df_exibicao = pd.DataFrame([
            {
                "#": idx + 1,
                "Data / Hora": r["data_hora"].strftime("%d/%m/%Y %H:%M:%S") if isinstance(r.get("data_hora"), datetime) else str(r.get("data_hora")),
                "Município": r.get("municipio", ""),
                "Bioma": r.get("bioma", ""),
                "Latitude": r.get("lat"),
                "Longitude": r.get("lon"),
                "Arquivo": r.get("arquivo_origem", ""),
            }
            for idx, r in enumerate(fatia_pagina, start=inicio_idx)
        ])

        st.dataframe(df_exibicao, use_container_width=True, hide_index=True)
        col_pag3.caption(f"Exibindo registros **{inicio_idx + 1}** a **{fim_idx}** de **{len(resultado.dados):,}**".replace(",", "."))

        # Botão de Exportação para CSV da base ordenada
        df_export = pd.DataFrame(resultado.dados)
        csv_bytes = df_export.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="📥 Exportar Dados Ordenados para CSV",
            data=csv_bytes,
            file_name=f"focos_ordenados_{nome_algo.lower().replace(' ', '_')}.csv",
            mime="text/csv",
        )

    else:
        # Modo: Comparar Todos os Algoritmos
        st.subheader(f"⚡ Comparativo de Todos os Algoritmos (N = {len(amostra_para_ordenar):,})".replace(",", "."))
        with st.spinner("Executando todos os 5 algoritmos de ordenação sobre a amostra selecionada..."):
            linhas_comp = []
            algos_instancias = [
                BubbleSort(),
                InsertionSort(),
                MergeSort(),
                QuickSort(),
                HeapSort(),
            ]

            for alg in algos_instancias:
                res = alg.ordenar(amostra_para_ordenar, key=func_chave, reverse=reverse)
                linhas_comp.append({
                    "Algoritmo": res.algoritmo,
                    "Complexidade": "O(n²)" if "Sort" in res.algoritmo and res.algoritmo in ["Bubble Sort", "Insertion Sort"] else "O(n log n)",
                    "Tempo (ms)": round(res.tempo_execucao_ms, 2),
                    "Tempo (s)": round(res.tempo_execucao_s, 4),
                    "Comparações": res.comparacoes,
                    "Trocas": res.trocas,
                    "Atribuições": res.atribuicoes,
                })

            df_comp = pd.DataFrame(linhas_comp)
            st.dataframe(
                df_comp.style.format({
                    "Tempo (ms)": "{:.2f}",
                    "Tempo (s)": "{:.4f}",
                    "Comparações": "{:,}",
                    "Trocas": "{:,}",
                    "Atribuições": "{:,}",
                }),
                use_container_width=True,
                hide_index=True,
            )

            # Gráficos comparativos no Streamlit
            col_g1, col_g2 = st.columns(2)
            with col_g1:
                st.markdown("#### Tempo de Execução (ms)")
                st.bar_chart(df_comp.set_index("Algoritmo")["Tempo (ms)"], color="#457B9D")
            with col_g2:
                st.markdown("#### Comparações de Chaves")
                st.bar_chart(df_comp.set_index("Algoritmo")["Comparações"], color="#E63946")

    # =================================================================
    # Abas com Gráficos Analíticos Interativos
    # =================================================================
    st.markdown("---")
    st.subheader("📊 Visualizações e Gráficos Analíticos")

    tab1, tab2, tab3, tab4 = st.tabs([
        "🌳 Biomas & Municípios",
        "📈 Série Temporal Mensal",
        "🎯 Análise Teórica de Complexidade",
        "🤖 Modelo de Machine Learning"
    ])

    stats = calcular_estatisticas_detalhadas(dados_filtrados)

    # Aba 1: Biomas e Top Municípios
    with tab1:
        col_b1, col_b2 = st.columns([1, 2])

        with col_b1:
            st.markdown("#### Distribuição por Bioma")
            df_biomas = pd.DataFrame([
                {"Bioma": b, "Focos": v["quantidade"], "Percentual": v["percentual"]}
                for b, v in stats["biomas"].items()
            ])
            if not df_biomas.empty:
                st.dataframe(
                    df_biomas.style.format({"Focos": "{:,}", "Percentual": "{:.1f}%"}),
                    use_container_width=True,
                    hide_index=True
                )
                st.bar_chart(df_biomas.set_index("Bioma")["Focos"], color="#2A9D8F")

        with col_b2:
            st.markdown("#### Municípios Mais Afetados")
            qtd_muni = len(stats["top10_municipios"])
            if qtd_muni > 5:
                top_n = st.slider(
                    "Quantidade de municípios a exibir no ranking:",
                    min_value=5,
                    max_value=min(25, max(6, qtd_muni)),
                    value=min(10, qtd_muni)
                )
                itens_muni = stats["top10_municipios"][:top_n]
            else:
                itens_muni = stats["top10_municipios"]
            df_muni = pd.DataFrame(
                [{"Município": item[0], "Focos": item[1], "% Total": item[2]} for item in itens_muni]
            )
            if not df_muni.empty:
                st.bar_chart(df_muni.set_index("Município")["Focos"], color="#457B9D")

    # Aba 2: Série Temporal
    with tab2:
        st.markdown("#### Evolução Mensal dos Focos de Queimada")
        st.caption("Demonstra a sazonalidade dos incêndios florestais no RS com picos característicos no mês de Agosto.")
        df_mensal = pd.DataFrame([
            {"Mês/Ano": k, "Focos": v} for k, v in stats["focos_por_mes_ano"].items()
        ])
        if not df_mensal.empty:
            st.line_chart(df_mensal.set_index("Mês/Ano")["Focos"], color="#E63946")

    # Aba 3: Análise Teórica de Complexidade
    with tab3:
        st.markdown("#### Comparativo Assintótico: $O(n^2)$ vs $O(n \\log n)$")
        st.markdown(
            """
            Neste experimento com diferentes tamanhos de entrada $N \\in \\{1.000, 5.000, 10.000, 25.000, 50.000\\}$:
            * **Algoritmos Quadráticos ($O(n^2)$ - Bubble e Insertion Sort)**: O número de comparações e o tempo crescem proporcionalmente ao quadrado da entrada ($N^2$). Para $N=10.000$, o Bubble Sort exigiu **~50 milhões de comparações** e mais de **110 segundos**.
            * **Algoritmos Eficientes ($O(n \\log n)$ - Merge, Quick e Heap Sort)**: O número de operações cresce de forma quase-linear ($N \\log_2 N$). Para $N=10.000$, exigiram menos de **200 mil comparações** e rodaram em menos de **0,4 segundos** (mais de **400x mais rápidos**).
            """
        )

        caminho_painel_png = DIRETORIO_RAIZ / "results" / "charts" / "painel_comparativo_completo.png"
        if caminho_painel_png.exists():
            st.image(str(caminho_painel_png), caption="Painel Completo de Performance gerado com Matplotlib", use_column_width=True)

    # Aba 4: Modelo de Machine Learning
    with tab4:
        st.markdown("#### Previsão da Quantidade Mensal de Focos (Machine Learning)")
        st.markdown(
            """
            **Abordagem Escolhida:** Previsão da quantidade mensal de focos por bioma (*Time Series Regression* com Random Forest).  
            **Justificativa:** Os dados do satélite de referência do RS no INPE fornecem dados temporais, geográficos e biomas consolidados. O modelo utiliza a periodicidade anual e os focos de meses anteriores (*lags*) para estimar o comportamento futuro.  
            **Pré-processamento com Algoritmo Manual:** Os registros brutos são obrigatoriamente ordenados pelo nosso **QuickSort manual** antes de calcular a série temporal e as defasagens.
            """
        )

        if st.button("🚀 Treinar e Avaliar Modelo de Previsão", type="primary"):
            with st.spinner("Treinando modelo Random Forest com validação temporal..."):
                try:
                    res_ml = treinar_modelo_previsao_focos(dados_filtrados)

                    col_m1, col_m2, col_m3 = st.columns(3)
                    col_m1.metric("MAE (Erro Médio Absoluto)", f"{res_ml.mae:.1f} focos")
                    col_m2.metric("RMSE (Raiz do Erro Quadrático)", f"{res_ml.rmse:.1f} focos")
                    col_m3.metric("R² Score", f"{res_ml.r2:.2f}")

                    st.info(f"💡 **Interpretação:** {res_ml.explicacao_metricas}")

                    st.markdown("##### 📋 Tabela de Previsões no Conjunto de Teste")
                    st.dataframe(res_ml.df_previsoes, use_container_width=True, hide_index=True)

                    st.markdown("##### 📈 Curva Comparativa: Focos Reais vs. Previstos")
                    df_graf = res_ml.df_previsoes.set_index("periodo")[["Focos Reais", "Focos Previstos"]]
                    st.line_chart(df_graf)

                    st.markdown("##### ⚖️ Importância das Variáveis Preditivas")
                    df_imp = pd.DataFrame(
                        list(res_ml.importancia_features.items()),
                        columns=["Variável", "Importância"]
                    ).sort_values(by="Importância", ascending=False)
                    st.bar_chart(df_imp.set_index("Variável")["Importância"], color="#2A9D8F")

                    with st.expander("⚠️ Limitações do Modelo"):
                        for item_lim in res_ml.limitacoes_modelo:
                            st.markdown(f"- {item_lim}")

                except Exception as exc_ml:
                    st.error(f"Erro ao treinar o modelo de Machine Learning: {exc_ml}")


if __name__ == "__main__":
    main()
