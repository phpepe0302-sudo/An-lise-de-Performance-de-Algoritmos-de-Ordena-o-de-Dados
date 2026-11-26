# Sistema para Análise de Performance de Algoritmos de Ordenação de Dados

**Trabalho Acadêmico de Estrutura de Dados — Ciência da Computação**  
**Tema:** Análise de Performance de Algoritmos de Ordenação aplicada a dados de focos de incêndio florestais detectados por satélite (INPE) no Rio Grande do Sul (anos 2023 e 2024).

---

## 📌 1. Visão Geral do Projeto

Este sistema foi desenvolvido como trabalho prático para a disciplina de **Estrutura de Dados**. O objetivo central é analisar empiricamente e teoricamente o comportamento e a eficiência assintótica de diferentes famílias de algoritmos de ordenação sobre uma base de dados reais de focos de calor e queimadas do **Instituto Nacional de Pesquisas Espaciais (INPE)** referente ao estado do Rio Grande do Sul (RS), cobrindo o período de 02/01/2023 a 31/12/2024 (3.397 registros consolidados).

### 🎯 Conformidade com as Regras Acadêmicas
- **Implementações Manuais Estritas**: Todos os algoritmos de ordenação foram implementados manualmente a partir dos fundamentos. É estritamente proibido o uso de `.sort()`, `sorted()`, `numpy.sort`, `pandas.sort_values` ou qualquer rotina pronta para a ordenação principal.
- **Isolamento do Pandas**: A biblioteca Pandas foi empregada **exclusivamente** para a leitura inicial dos arquivos CSV brutos e posterior conversão imediata para listas de dicionários nativos com tipos primitivos de Python.
- **Imutabilidade e Segurança**: Nenhuma ordenação modifica a lista original do usuário (todas as operações trabalham sobre cópias defensivas independentes).
- **Contador de Operações Atômicas**: Cada algoritmo audita com precisão o número de comparações de chaves, trocas (*swaps*), atribuições em vetores e tempo de CPU em alta resolução (`time.perf_counter`).
- **Segurança contra Estouro de Recursão (`RecursionError`)**:
  - **Quick Sort**: Utiliza particionamento de Hoare com escolha de pivô por **Mediana de Três** (*Median-of-Three*) e pilha explícita em memória para limitar a profundidade máxima a $O(\log n)$.
  - **Merge Sort**: Implementado no modelo **Bottom-Up (iterativo)**, operando com um único vetor auxiliar pré-alocado e zero chamadas recursivas.
  - **Heap Sort**: Implementado com *heapify* puramente iterativo e memória auxiliar $O(1)$.

---

## 📊 2. Matriz de Complexidade Teórica dos Algoritmos

| Algoritmo | Família | Melhor Caso | Caso Médio | Pior Caso | Memória Auxiliar | Pilha de Execução | Estabilidade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Bubble Sort** | Quadrática | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | $O(1)$ | **Estável** |
| **Insertion Sort** | Quadrática | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | $O(1)$ | **Estável** |
| **Merge Sort** | Dividir e Conquistar | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | $O(1)$ (Iterativo) | **Estável** |
| **Quick Sort** | Particionamento | $O(n \log n)$ | $O(n \log n)$ | $O(n^2)$ | $O(\log n)$ (Pilha) | $O(1)$ (Iterativo) | Não Estável |
| **Heap Sort** | Baseada em Heap | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(1)$ | $O(1)$ (Iterativo) | Não Estável |

---

## 📂 3. Estrutura de Pastas e Módulos

```text
APS_4_SEM/
│
├── data/
│   └── raw/                              # CSVs oficiais do INPE (2023 e 2024 - RS)
│       ├── focos_br_rs_ref_2023.csv
│       └── focos_br_rs_ref_2024.csv
│
├── src/
│   ├── data_loader/                      # Ingestão, validação dinâmica de cabeçalhos e limpeza
│   │   ├── downloader.py                 # Download automatizado do Dataserver do INPE
│   │   └── loader.py                     # Carga e conversão para lista de dicionários
│   │
│   ├── sorting/                          # Implementações MANUAIS dos algoritmos
│   │   ├── base.py                       # Classe base abstrata AlgoritmoOrdenacao
│   │   ├── bubble_sort.py                # Bubble Sort com parada antecipada
│   │   ├── insertion_sort.py             # Insertion Sort com deslocamento
│   │   ├── merge_sort.py                 # Merge Sort Iterativo Bottom-Up (sem recursão)
│   │   ├── quick_sort.py                 # Quick Sort com Mediana de Três e Pilha Explícita
│   │   ├── heap_sort.py                  # Heap Sort in-place com heapify iterativo
│   │   └── demonstracao.py               # Script de validação experimental direta
│   │
│   ├── criteria/                         # Critérios e funções extratoras de chaves
│   │   └── keys.py                       # data_hora, municipio, bioma, latitude, longitude
│   │
│   ├── metrics/                          # Instrumentação e benchmarks
│   │   ├── tracker.py                    # ContadorOperacoes e ResultadoOrdenacao
│   │   └── benchmark.py                  # Bateria multi-escala N=[1k..50k] e projeções O(n²)
│   │
│   ├── visualization/                    # Relatórios analíticos e gráficos Matplotlib
│   │   ├── analytics.py                  # Estatísticas de biomas, top 10 e sazonalidade mensal
│   │   └── charts.py                     # Geração de gráficos PNG (300 DPI, modo Agg)
│   │
│   ├── ml/                               # Modelo Preditivo de Machine Learning
│   │   └── predictor.py                  # Random Forest para previsão mensal de focos por bioma
│   │
│   └── ui/                               # Interfaces com o Usuário
│       ├── cli.py                        # Terminal interativo com menus e paginação
│       ├── dashboard.py                  # Painel Web Interativo completo com Streamlit
│       └── exporter.py                   # Exportador formatado de dados e relatórios para CSV
│
├── tests/                                # Suíte de Testes Automatizados
│   ├── test_data_loader.py               # Testes unitários do carregador e sanitizador
│   ├── test_sorting.py                   # Testes unitários dos algoritmos (unittest)
│   └── test_pytest_suite.py              # Suíte completa com 56 testes parametrizados (pytest)
│
├── results/                              # Artefatos gerados
│   ├── charts/                           # Imagens PNG dos gráficos gerados
│   └── reports/                          # Relatórios tabulados e benchmarks em CSV
│
├── main.py                               # Ponto de entrada CLI unificado
├── app.py                                # Ponto de entrada do Dashboard Streamlit
├── gerar_relatorio_codigo.py             # Gerador do relatório completo de linhas de código
├── relatorio_codigo.txt                  # Relatório de código-fonte numerado (4.454 linhas)
├── executar.bat / executar.ps1           # Atalhos de execução do menu principal
├── painel.bat / painel.ps1               # Atalhos de execução do painel Streamlit
├── requirements.txt                      # Dependências do projeto
└── README.md                             # Documentação técnica e acadêmica do projeto
```

---

## ⚙️ 4. Instalação e Pré-requisitos

### Pré-requisitos
- **Python 3.10+** (testado e homologado no Python 3.12).
- Sistema Operacional: Windows, Linux ou macOS.

### Instalação das Dependências
Clone ou acerte a pasta do projeto e instale as dependências listadas no `requirements.txt`:

```bash
pip install -r requirements.txt
```

---

## 🚀 5. Como Executar

O projeto oferece múltiplas interfaces para atender a diferentes cenários de avaliação:

### A. Menu Interativo via Terminal (CLI)
Abre o menu interativo com suporte a paginação de registros, seleção de critérios, comparação lado a lado e exportação para CSV:

```bash
python main.py
```
*(No Windows, você também pode dar dois cliques no atalho `executar.bat` ou executar `.\executar.ps1`)*.

### B. Painel Web Interativo (Streamlit Dashboard)
Inicia uma aplicação web completa no navegador com filtros dinâmicos de período, bioma e município, gráficos analíticos interativos e cartões de métricas:

```bash
streamlit run app.py
```
*Ou pelo módulo principal:*
```bash
python main.py --dashboard
```
*(No Windows, também disponível dando dois cliques em `painel.bat` ou executando `.\painel.ps1`)*.

O painel será aberto automaticamente no endereço: `http://localhost:8501`.

### C. Bateria de Benchmark de Complexidade ($O(n^2)$ vs $O(n \log n)$)
Executa a bateria automatizada de testes para $N \in \{1.000, 5.000, 10.000, 25.000, 50.000\}$, salva a planilha em CSV e gera os gráficos de complexidade:

```bash
python main.py --benchmark
```

### D. Relatório Analítico de Dados e Geração de Gráficos PNG
Calcula os totais por bioma, o ranking dos 10 municípios mais afetados, a série temporal mês a mês e salva 3 gráficos visuais em alta resolução:

```bash
python main.py --relatorio
```

### E. Execução dos Testes Automatizados (pytest)
Executa a suíte de 56 testes automatizados validando ordenação por todos os critérios, casos de borda e coerência dos contadores:

```bash
pytest tests/test_pytest_suite.py -v
```
*Ou via unittest padrão:*
```bash
python main.py --test
```

### F. Geração do Relatório de Linhas de Código
Gera o arquivo consolidado `relatorio_codigo.txt` contendo todos os 33 arquivos-fonte do projeto devidamente numerados linha a linha:

```bash
python gerar_relatorio_codigo.py
```

---

## 📈 6. Resultados Experimentais Obtidos

### A. Resumo da Base Real de Queimadas (RS - INPE)
* **Total de registros consolidados**: 3.397 focos
* **Período coberto**: 02/01/2023 17:09:00 até 31/12/2024 17:47:00
* **Municípios distintos com focos**: 267 municípios
* **Distribuição por Bioma**:
  * Mata Atlântica: 2.256 focos (**66,41%**)
  * Pampa: 1.141 focos (**33,59%**)
* **Top 3 Municípios com Mais Focos**:
  1. São Francisco de Paula: 566 focos (16,66%)
  2. Bom Jesus: 346 focos (10,19%)
  3. Cambará do Sul: 183 focos (5,39%)
* **Sazonalidade Temporal**: Picos anuais concentrados no mês de **Agosto** (812 focos em 2023 e 726 focos em 2024).

### B. Evidência Empírica de Complexidade Assintótica

Na bateria de benchmark sobre a ordenação cronológica:
* Para $N = 10.000$ registros:
  * **Bubble Sort**: realizou **49.977.795 comparações** e demorou **110,41 segundos**.
  * **Insertion Sort**: realizou **24.716.417 comparações** e demorou **47,20 segundos**.
  * **Merge Sort**: realizou apenas **123.577 comparações** e demorou **0,39 segundos**.
  * **Quick Sort**: realizou apenas **191.619 comparações** e demorou **0,25 segundos**.
* **Fator de Aceleração**: O Quick Sort foi **436 vezes mais rápido** que o Bubble Sort para $N=10.000$, demonstrando a superioridade prática e assintótica dos algoritmos $O(n \log n)$.

---

## 🤖 7. Módulo de Aprendizado de Máquina (Machine Learning)

* **Abordagem Escolhida**: Previsão da Quantidade Mensal de Focos de Incêndio por Bioma (*Time Series Regression* com Random Forest).
* **Pré-processamento com Algoritmo Manual**: O pipeline utiliza o **QuickSort manual** para ordenar cronologicamente toda a base de dados antes da engenharia de atributos (transformação cíclica de mês com seno/cosseno, categorização de bioma e variáveis de defasagem *lag-1* e *lag-2*).
* **Métricas Obtidas**:
  * **MAE (Erro Médio Absoluto)**: ~24,0 focos/mês.
  * **RMSE (Raiz do Erro Quadrático Médio)**: ~30,18 focos/mês.
* **Limitações Documentadas**: A série histórica é restrita a 24 meses (2023-2024), limitando a modelagem de ciclos climáticos plurianuais (El Niño/La Niña), e foi impactada por anomalias meteorológicas extremas (as enchentes históricas de maio de 2024 no Rio Grande do Sul).

---

## 👥 8. Informações Acadêmicas
- **Curso**: Bacharelado em Ciência da Computação
- **Semestre**: 4º Semestre
- **Disciplina**: Estrutura de Dados
- **Linguagem**: Python 3.12
