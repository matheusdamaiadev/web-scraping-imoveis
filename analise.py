
import csv
from collections import defaultdict

# Configuração
limite_bairro = 3  # Trocar para 50 na análise definitiva

# Ler os imóveis do arquivo CSV
imoveis = []

with open("imoveis.csv", "r", encoding="utf-8") as arquivo:
    leitor = csv.DictReader(arquivo)

    for linha in leitor:
        linha["preco"] = float(linha["preco"])
        linha["area_util"] = float(linha["area_util"])
        linha["area_total"] = float(linha["area_total"])

        imoveis.append(linha)

print("Total de imóveis carregados:", len(imoveis))


# Separar os imóveis por bairro
bairros = defaultdict(list)

for imovel in imoveis:
    bairro = imovel["bairro"]

    if bairro:
        bairros[bairro].append(imovel)

print("\nTotal de bairros encontrados:", len(bairros))


# Analisar os bairros
print("\n========================================")
print("ANÁLISE DOS BAIRROS")
print("========================================")

bairros_analisados = 0

for bairro, lista_imoveis in bairros.items():

    # Ignorar bairros abaixo do limite definido
    if len(lista_imoveis) < limite_bairro:
        continue

    precos_m2_util = []
    precos_m2_geral = []

    for imovel in lista_imoveis:

        preco = imovel["preco"]
        area_util = imovel["area_util"]
        area_total = imovel["area_total"]

        if area_util <= 0 or area_total <= 0:
            continue

        # Preço por metro quadrado útil
        preco_m2_util = preco / area_util

        # Média entre área útil e área total
        area_media = (area_util + area_total) / 2

        # Preço por metro quadrado geral
        preco_m2_geral = preco / area_media

        precos_m2_util.append(preco_m2_util)
        precos_m2_geral.append(preco_m2_geral)

        # Guardar o valor para ordenar os imóveis
        imovel["preco_m2_geral"] = preco_m2_geral

    if not precos_m2_util:
        continue

    # Calcular as médias do bairro
    media_util = sum(precos_m2_util) / len(precos_m2_util)
    media_geral = sum(precos_m2_geral) / len(precos_m2_geral)

    bairros_analisados += 1

    print(f"\nBAIRRO: {bairro}")
    print("Quantidade de anúncios:", len(lista_imoveis))

    print(f"Média do preço por m² útil: R$ {media_util:,.2f}")
    print(f"Média do preço por m² geral: R$ {media_geral:,.2f}")

    # Selecionar os imóveis com dados válidos
    imoveis_validos = [
        imovel for imovel in lista_imoveis
        if "preco_m2_geral" in imovel
    ]

    # Ordenar pelo menor preço por m² geral
    imoveis_ordenados = sorted(
        imoveis_validos,
        key=lambda imovel: imovel["preco_m2_geral"]
    )

    print("\nTRÊS IMÓVEIS MAIS BARATOS POR M² GERAL:")

    for posicao, imovel in enumerate(imoveis_ordenados[:3], start=1):

        print(f"\n{posicao}º lugar")
        print("Preço: R$", f"{imovel['preco']:,.2f}")
        print("Área útil:", imovel["area_util"], "m²")
        print("Área total:", imovel["area_total"], "m²")

        print(
            "Preço por m² geral: R$",
            f"{imovel['preco_m2_geral']:,.2f}"
        )

        print("Link:", imovel["link"])


# Resumo final
print("\n========================================")
print("RESUMO")
print("========================================")

print("Total de imóveis carregados:", len(imoveis))
print("Total de bairros encontrados:", len(bairros))

print(
    f"Bairros com pelo menos {limite_bairro} anúncios:",
    bairros_analisados
)

if bairros_analisados < 8:
    print(
        f"\nAinda não existem 8 bairros com pelo menos "
        f"{limite_bairro} anúncios."
    )
    print("Será necessário aumentar a quantidade de imóveis coletados.")

print("\nQUANTIDADE DE IMÓVEIS POR BAIRRO:")

for bairro, lista_imoveis in sorted(
    bairros.items(),
    key=lambda item: len(item[1]),
    reverse=True
):
    print(bairro, "-", len(lista_imoveis), "anúncios")
