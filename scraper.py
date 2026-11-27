
import requests
import re
import csv
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Configurações
endereco = "https://www.chavesnamao.com.br/casas-a-venda/sc-joinville/"

cabecalhos = {
    "User-Agent": "Mozilla/5.0"
}

limite_imoveis = 120
nome_arquivo = "imoveis.csv"

sessao = requests.Session()
sessao.headers.update(cabecalhos)


# Extrair informações usando expressões regulares
def extrair(padrao, texto, valor_padrao=""):
    resultado = re.search(padrao, texto)

    if resultado:
        return resultado.group(1)

    return valor_padrao


# Converter valores para números
def converter_numero(valor):
    if not valor or valor == "null":
        return 0

    return int(valor)


# Acessar um anúncio e extrair seus dados
def extrair_imovel(link):

    try:
        resposta = sessao.get(link, timeout=20)

        if resposta.status_code != 200:
            print("Erro ao acessar:", link)
            return None

        pagina = BeautifulSoup(resposta.text, "html.parser")

        dados_script = ""

        for script in pagina.find_all("script"):
            conteudo = script.string or script.get_text()

            if conteudo and "rawPrice" in conteudo:
                dados_script = conteudo
                break

        if not dados_script:
            return None

        preco = extrair(r'\\"rawPrice\\":(\d+)', dados_script)

        area_total = extrair(
            r'\\"area\\":\{\\"total\\":\\"(\d+)\\"',
            dados_script
        )

        area_util = extrair(
            r'\\"area\\":\{.*?\\"useful\\":\\"(\d+)\\"',
            dados_script
        )

        quartos = extrair(
            r'\\"bedrooms\\":\{\\"count\\":(null|\d+)',
            dados_script,
            "0"
        )

        suites = extrair(
            r'\\"suites\\":\{\\"count\\":(null|\d+)',
            dados_script,
            "0"
        )

        banheiros = extrair(
            r'\\"bathrooms\\":\{\\"count\\":(null|\d+)',
            dados_script,
            "0"
        )

        garagens = extrair(
            r'\\"garages\\":\{\\"count\\":(null|\d+)',
            dados_script,
            "0"
        )

        bairro = extrair(
            r'\\"location\\":\{.*?\\"neighborhood\\":\{\\"id\\":\d+,\\"name\\":\\"([^"\\]+)',
            dados_script
        )

        if not preco or not area_util or not area_total:
            return None

        imovel = {
            "preco": converter_numero(preco),
            "area_util": converter_numero(area_util),
            "area_total": converter_numero(area_total),
            "quartos": converter_numero(quartos),
            "suites": converter_numero(suites),
            "banheiros": converter_numero(banheiros),
            "garagens": converter_numero(garagens),
            "bairro": bairro,
            "link": link
        }

        return imovel

    except requests.RequestException as erro:
        print("Erro na requisição:", erro)
        return None


# Campos do CSV
campos = [
    "preco",
    "area_util",
    "area_total",
    "quartos",
    "suites",
    "banheiros",
    "garagens",
    "bairro",
    "link"
]

total_imoveis = 0
links_coletados = set()

with open(nome_arquivo, "w", newline="", encoding="utf-8") as arquivo:

    escritor = csv.DictWriter(arquivo, fieldnames=campos)
    escritor.writeheader()

    numero_pagina = 1

    while total_imoveis < limite_imoveis:

        endereco_pagina = endereco + "?pg=" + str(numero_pagina)

        print("\nAcessando página:", numero_pagina)

        try:
            resposta = sessao.get(endereco_pagina, timeout=20)

            if resposta.status_code != 200:
                print("Não foi possível acessar a página.")
                break

        except requests.RequestException as erro:
            print("Erro ao acessar página:", erro)
            break

        conteudoHTML = BeautifulSoup(
            resposta.text,
            "html.parser"
        )

        # Encontrar os links dos anúncios
        links_anuncios = []

        for anuncio in conteudoHTML.select("a"):

            link = anuncio.get("href")

            if link and "/imovel/" in link:

                link_completo = urljoin(endereco_pagina, link)

                if link_completo not in links_anuncios:
                    links_anuncios.append(link_completo)

        # Remover anúncios repetidos
        novos_links = []

        for link in links_anuncios:

            if link not in links_coletados:
                novos_links.append(link)
                links_coletados.add(link)

        print("Anúncios encontrados:", len(links_anuncios))
        print("Novos anúncios:", len(novos_links))
        print("Anúncios repetidos:", len(links_anuncios) - len(novos_links))

        # Parar se não houver novos anúncios
        if not novos_links:
            print("Nenhum anúncio novo. Encerrando coleta.")
            break

        # Acessar cada anúncio
        for link in novos_links:

            if total_imoveis >= limite_imoveis:
                break

            imovel = extrair_imovel(link)

            if imovel:

                escritor.writerow(imovel)
                arquivo.flush()

                total_imoveis += 1

                if total_imoveis % 10 == 0:
                    print(
                        "Imóveis salvos:",
                        total_imoveis,
                        "/",
                        limite_imoveis
                    )

            time.sleep(0.5)

        numero_pagina += 1

        time.sleep(1)


print("\n================================")
print("COLETA FINALIZADA")
print("Total de imóveis salvos:", total_imoveis)
print("Arquivo:", nome_arquivo)
print("================================")
