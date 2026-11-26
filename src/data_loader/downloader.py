"""
Utilitário para download dos arquivos CSV de focos de queimada do INPE.
"""

from pathlib import Path
import urllib.request
import zipfile


URL_BASE_INPE_RS = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/anual/EstadosBr_sat_ref/RS/"

ARQUIVOS_RS = [
    "focos_br_rs_ref_2023.zip",
    "focos_br_rs_ref_2024.zip",
]


def baixar_e_extrair_dados(diretorio_destino: str | Path) -> list[Path]:
    """
    Baixa os arquivos .zip de 2023 e 2024 do Rio Grande do Sul e extrai os CSVs correspondentes.

    Parâmetros:
        diretorio_destino: Diretório onde os arquivos serão salvos (ex: data/raw/).

    Retorna:
        Lista de caminhos dos arquivos CSV extraídos.
    """
    destino = Path(diretorio_destino)
    destino.mkdir(parents=True, exist_ok=True)
    caminhos_csv: list[Path] = []

    for nome_zip in ARQUIVOS_RS:
        caminho_zip = destino / nome_zip
        nome_csv = nome_zip.replace(".zip", ".csv")
        caminho_csv = destino / nome_csv

        # Se o CSV já existe, não precisa baixar novamente
        if caminho_csv.exists() and caminho_csv.stat().st_size > 0:
            caminhos_csv.append(caminho_csv)
            continue

        url_completa = URL_BASE_INPE_RS + nome_zip
        print(f"Baixando {nome_zip} de {url_completa}...")
        urllib.request.urlretrieve(url_completa, caminho_zip)

        print(f"Extraindo {nome_zip}...")
        with zipfile.ZipFile(caminho_zip, "r") as zf:
            zf.extractall(destino)

        if caminho_csv.exists():
            caminhos_csv.append(caminho_csv)

    return caminhos_csv


if __name__ == "__main__":
    dir_raw = Path(__file__).resolve().parent.parent.parent / "data" / "raw"
    csvs = baixar_e_extrair_dados(dir_raw)
    print(f"Arquivos prontos em {dir_raw}: {[f.name for f in csvs]}")
