"""
Confere o relatório sem abrir o Power BI.

1. Todo campo usado nos visuais existe no modelo (uma medida renomeada quebraria um visual em silêncio).
2. Todo botão aponta para um indicador ou uma página que existe, e todo indicador mexe em visuais que existem.
3. Os números da tabela "Conferência dos números" do README são a soma direta da planilha.

Uso: python -m pytest tests/
"""
import json
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
MODELO = RAIZ / "powerbi/RelatorioVendas.SemanticModel/definition/tables"
RELATORIO = RAIZ / "powerbi/RelatorioVendas.Report/definition"


def nome(txt):
    return txt.strip().strip("'")


def visuais():
    # o mesmo nome pode aparecer nas duas páginas (botões da barra lateral), por isso a chave é página/visual
    return {f"{arq.parents[2].name}/{arq.parent.name}": json.loads(arq.read_text(encoding="utf-8"))
            for arq in RELATORIO.glob("pages/*/visuals/*/visual.json")}


def test_campos_dos_visuais_existem():
    campos = set()
    for arq in MODELO.glob("*.tmdl"):
        texto = arq.read_text(encoding="utf-8")
        tabela = nome(re.search(r"^table (.+)$", texto, re.M).group(1))
        campos |= {(tabela, nome(c)) for c in re.findall(r"^\t(?:column|measure) ('[^']+'|[^ =\n]+)", texto, re.M)}

    usados = re.findall(r'"Entity": "([^"]+)"\s*}\s*},\s*"Property": "([^"]+)"',
                        "".join(a.read_text(encoding="utf-8") for a in RELATORIO.glob("pages/*/visuals/*/visual.json")))
    assert usados, "nenhum visual encontrado"
    for tabela, campo in usados:
        assert (tabela, campo) in campos, f"{tabela}[{campo}] é usado num visual mas não existe no modelo"


def test_botoes_e_indicadores_apontam_para_algo_que_existe():
    paginas = {p.name for p in (RELATORIO / "pages").iterdir() if p.is_dir()}
    indicadores = {json.loads(a.read_text(encoding="utf-8"))["name"]: json.loads(a.read_text(encoding="utf-8"))
                   for a in (RELATORIO / "bookmarks").glob("*.bookmark.json")}
    todos = visuais()

    acoes = 0
    for nome_visual, v in todos.items():
        for link in v["visual"].get("visualContainerObjects", {}).get("visualLink", []):
            p = link["properties"]
            tipo = p["type"]["expr"]["Literal"]["Value"].strip("'")
            if tipo == "Bookmark":
                alvo = p["bookmark"]["expr"]["Literal"]["Value"].strip("'")
                assert alvo in indicadores, f"{nome_visual} aponta para o indicador {alvo}, que não existe"
            elif tipo == "PageNavigation":
                alvo = p["navigationSection"]["expr"]["Literal"]["Value"].strip("'")
                assert alvo in paginas, f"{nome_visual} aponta para a página {alvo}, que não existe"
            acoes += 1
    assert acoes >= 9, "faltam botões: são 4 de troca de visual, 1 de limpar filtro e 2 de navegação em cada página"

    for nome_ind, ind in indicadores.items():
        pagina = ind["explorationState"]["activeSection"]
        for alvo in ind["options"]["targetVisualNames"]:
            assert f"{pagina}/{alvo}" in todos, f"o indicador {nome_ind} mexe no visual {alvo}, que não existe"


def test_readme_bate_com_a_planilha():
    df = pd.read_excel(RAIZ / "dados/Financial Sample.xlsx").rename(columns={" Sales": "Sales"})
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    br = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    for coluna in ["Sales", "Discounts", "COGS", "Profit"]:
        assert br(df[coluna].sum()) in readme, f"total de {coluna} não bate"
    for segmento, linha in df.groupby("Segment")[["Sales", "Profit"]].sum().iterrows():
        assert br(linha["Sales"]) in readme, f"vendas de {segmento} não batem"
        assert br(linha["Profit"]) in readme, f"lucro de {segmento} não bate"
    assert br(df.loc[df["Year"] == 2014, "Sales"].sum()) in readme, "vendas de 2014 não batem"
