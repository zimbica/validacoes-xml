import os
import xml.etree.ElementTree as ET
from decimal import Decimal
from datetime import datetime


def remover_namespace(tag):
    return tag.split("}", 1)[1] if "}" in tag else tag


def to_decimal(texto):
    try:
        return Decimal(texto.replace(",", "."))
    except:
        return Decimal("0.00")


def extrair_chave(root):
    # tenta pegar pela tag chNFe
    for elem in root.iter():
        if remover_namespace(elem.tag) == "chNFe":
            return (elem.text or "").strip()

    # tenta pegar pelo atributo Id
    for elem in root.iter():
        if "Id" in elem.attrib:
            return elem.attrib["Id"].replace("NFe", "").replace("ID", "")

    return ""


def eh_evento_cancelamento(root):
    for elem in root.iter():
        tag = remover_namespace(elem.tag)

        if tag == "tpEvento" and (elem.text or "").strip() == "110111":
            return True

    return False


def extrair_dados_nfe(root):
    valores = {
        "servicos": Decimal("0.00"),
        "frete": Decimal("0.00"),
        "pis": Decimal("0.00"),
        "cofins": Decimal("0.00"),
    }

    numero = ""
    data = ""

    for elem in root.iter():
        tag = remover_namespace(elem.tag)
        texto = (elem.text or "").strip()

        if tag == "nNF":
            numero = texto

        if tag in ["dhEmi", "dEmi"] and texto:
            try:
                data = datetime.fromisoformat(texto.split("T")[0]).strftime("%d/%m/%Y")
            except:
                data = texto

        if tag == "vProd":
            valores["servicos"] += to_decimal(texto)

        if tag == "vFrete":
            valores["frete"] += to_decimal(texto)

        if tag == "vPIS":
            valores["pis"] += to_decimal(texto)

        if tag == "vCOFINS":
            valores["cofins"] += to_decimal(texto)

    impostos = valores["pis"] + valores["cofins"]
    total = valores["servicos"] + valores["frete"]

    return {
        "Numero": numero,
        "Data": data,
        "Servicos": float(valores["servicos"]),
        "Frete": float(valores["frete"]),
        "Impostos": float(impostos),
        "Total": float(total),
    }


def processar_arquivos(lista_arquivos):
    notas = {}
    canceladas = set()

    for caminho in lista_arquivos:
        if not caminho.lower().endswith(".xml"):
            continue

        try:
            tree = ET.parse(caminho)
            root = tree.getroot()

            chave = extrair_chave(root)

            if eh_evento_cancelamento(root):
                if chave:
                    canceladas.add(chave)
                continue

            dados = extrair_dados_nfe(root)
            if chave:
                notas[chave] = dados

        except:
            pass

    resultado = []

    for chave, dados in notas.items():
        status = "CANCELADO" if chave in canceladas else "AUTORIZADO"
        dados["Chave"] = chave
        dados["Status"] = status
        resultado.append(dados)

    return resultado


def processar_pasta(pasta):
    arquivos = [os.path.join(pasta, a) for a in os.listdir(pasta)]
    return processar_arquivos(arquivos)


def processar_xml_unico(caminho):
    return processar_arquivos([caminho])