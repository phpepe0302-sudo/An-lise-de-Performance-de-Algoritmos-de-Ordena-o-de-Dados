"""
Suíte de Testes Automatizados com Pytest.

Projeto Acadêmico: Sistema para Análise de Performance de Algoritmos de Ordenação.
Disciplina: Estrutura de Dados - Ciência da Computação.
"""

from datetime import datetime, timedelta
import random
import pytest

from src.criteria.keys import (
    chave_data_hora,
    chave_municipio,
    chave_bioma,
)
from src.sorting.bubble_sort import BubbleSort
from src.sorting.insertion_sort import InsertionSort
from src.sorting.merge_sort import MergeSort
from src.sorting.quick_sort import QuickSort
from src.sorting.heap_sort import HeapSort
from src.ml.predictor import treinar_modelo_previsao_focos, ResultadoModeloML


# Fixture com instâncias de todos os algoritmos implementados
@pytest.fixture(params=[
    BubbleSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
], ids=["BubbleSort", "InsertionSort", "MergeSort", "QuickSort", "HeapSort"])
def algoritmo(request):
    """Retorna uma nova instância de cada algoritmo para execução parametrizada."""
    return request.param()


@pytest.fixture
def registros_amostra():
    """Gera uma lista realista de dicionários representando focos de queimada."""
    municipios = ["BAGÉ", "SÃO FRANCISCO DE PAULA", "BOM JESUS", "PELOTAS", "CANGUÇU", "VACARIA"]
    biomas = ["Mata Atlântica", "Pampa"]
    data_base = datetime(2023, 1, 1, 12, 0, 0)

    dados = []
    random.seed(123)
    for i in range(40):
        dados.append({
            "id": f"foco_{i}",
            "data_hora": data_base + timedelta(days=random.randint(0, 700), hours=random.randint(0, 23)),
            "municipio": random.choice(municipios),
            "bioma": random.choice(biomas),
            "lat": round(-30.0 + random.uniform(-2.0, 2.0), 4),
            "lon": round(-52.0 + random.uniform(-2.0, 2.0), 4),
        })
    return dados


# =====================================================================
# 1. Testes de Corretude por Critério (comparando com sorted() no teste)
# =====================================================================

def test_ordenacao_por_data(algoritmo, registros_amostra):
    """Valida se o algoritmo ordena cronologicamente de forma idêntica ao sorted()."""
    esperado = sorted(registros_amostra, key=chave_data_hora, reverse=False)
    resultado = algoritmo.ordenar(registros_amostra, key=chave_data_hora, reverse=False)
    assert resultado.dados == esperado

    esperado_rev = sorted(registros_amostra, key=chave_data_hora, reverse=True)
    resultado_rev = algoritmo.ordenar(registros_amostra, key=chave_data_hora, reverse=True)
    assert resultado_rev.dados == esperado_rev


def test_ordenacao_por_bioma(algoritmo, registros_amostra):
    """Valida se o algoritmo ordena alfabeticamente por bioma de forma estável ou correta."""
    # Como alguns algoritmos não são estáveis, comparamos as chaves ordenadas
    chaves_esperadas = [chave_bioma(r) for r in sorted(registros_amostra, key=chave_bioma, reverse=False)]
    resultado = algoritmo.ordenar(registros_amostra, key=chave_bioma, reverse=False)
    chaves_obtidas = [chave_bioma(r) for r in resultado.dados]
    assert chaves_obtidas == chaves_esperadas


def test_ordenacao_por_municipio(algoritmo, registros_amostra):
    """Valida ordenação alfabética por município (crescente e decrescente)."""
    chaves_esperadas = [chave_municipio(r) for r in sorted(registros_amostra, key=chave_municipio, reverse=False)]
    resultado = algoritmo.ordenar(registros_amostra, key=chave_municipio, reverse=False)
    chaves_obtidas = [chave_municipio(r) for r in resultado.dados]
    assert chaves_obtidas == chaves_esperadas

    chaves_esperadas_rev = [chave_municipio(r) for r in sorted(registros_amostra, key=chave_municipio, reverse=True)]
    resultado_rev = algoritmo.ordenar(registros_amostra, key=chave_municipio, reverse=True)
    chaves_obtidas_rev = [chave_municipio(r) for r in resultado_rev.dados]
    assert chaves_obtidas_rev == chaves_esperadas_rev


# =====================================================================
# 2. Testes de Coerência dos Contadores de Operações
# =====================================================================

def test_contadores_maiores_que_zero(algoritmo, registros_amostra):
    """Garante que comparações e atribuições sejam estritamente maiores que zero em listas desordenadas."""
    resultado = algoritmo.ordenar(registros_amostra, key=chave_data_hora)
    assert resultado.comparacoes > 0
    assert resultado.atribuicoes > 0
    assert resultado.tempo_execucao_s >= 0.0
    assert resultado.tamanho_entrada == len(registros_amostra)


def test_contadores_crescentes_com_tamanho_entrada(algoritmo):
    """Verifica se as operações aumentam estritamente quando o tamanho da entrada cresce de N=20 para N=100."""
    random.seed(99)
    dados_pequenos = [random.randint(1, 1000) for _ in range(20)]
    dados_maiores = [random.randint(1, 1000) for _ in range(100)]

    res_pequeno = algoritmo.ordenar(dados_pequenos)
    res_maior = algoritmo.ordenar(dados_maiores)

    assert res_maior.comparacoes > res_pequeno.comparacoes
    assert res_maior.atribuicoes > res_pequeno.atribuicoes
    assert res_maior.tamanho_entrada == 100
    assert res_pequeno.tamanho_entrada == 20


# =====================================================================
# 3. Testes de Casos de Borda (Edge Cases)
# =====================================================================

def test_caso_borda_lista_vazia(algoritmo):
    """Lista vazia não deve lançar exceção e deve retornar contadores zerados."""
    resultado = algoritmo.ordenar([])
    assert resultado.dados == []
    assert resultado.tamanho_entrada == 0
    assert resultado.comparacoes == 0
    assert resultado.trocas == 0


def test_caso_borda_um_elemento(algoritmo):
    """Lista com 1 elemento deve retornar o mesmo elemento com tamanho 1."""
    resultado = algoritmo.ordenar([42])
    assert resultado.dados == [42]
    assert resultado.tamanho_entrada == 1


def test_caso_borda_valores_repetidos(algoritmo):
    """Lista com muitos valores duplicados deve ser ordenada sem corrupção."""
    dados = [5, 2, 8, 2, 5, 2, 1, 8, 1, 5]
    resultado = algoritmo.ordenar(dados)
    assert resultado.dados == sorted(dados)


def test_caso_borda_dados_ja_ordenados(algoritmo):
    """Lista já ordenada deve ser processada corretamente."""
    dados = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    resultado = algoritmo.ordenar(dados)
    assert resultado.dados == dados


def test_caso_borda_ordem_inversa(algoritmo):
    """Lista em ordem estritamente invertida deve ser totalmente ordenada."""
    dados = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
    resultado = algoritmo.ordenar(dados)
    assert resultado.dados == sorted(dados)


def test_imutabilidade_lista_entrada(algoritmo, registros_amostra):
    """A lista original nunca pode ser modificada (trabalho sobre cópia)."""
    copia_controle = list(registros_amostra)
    algoritmo.ordenar(registros_amostra, key=chave_data_hora)
    assert registros_amostra == copia_controle


# =====================================================================
# 4. Teste de Integração do Módulo de Machine Learning
# =====================================================================

def test_modulo_machine_learning(registros_amostra):
    """Verifica se o treinamento da regressão temporal executa e gera métricas válidas."""
    res_ml = treinar_modelo_previsao_focos(registros_amostra, test_size=0.25)
    assert isinstance(res_ml, ResultadoModeloML)
    assert res_ml.mae >= 0.0
    assert res_ml.rmse >= 0.0
    assert len(res_ml.df_previsoes) > 0
    assert len(res_ml.limitacoes_modelo) >= 3
