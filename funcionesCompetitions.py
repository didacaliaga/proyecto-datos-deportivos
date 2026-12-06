"""
Scraping de World Athletics: competiciones
Diseño de funciones para crear el programa de scraping
"""

import requests
from bs4 import BeautifulSoup
import json

# BLOQUE GENERADO CON IA (CLAUDE): módulos y funciones sugeridos por la inteligencia artificial
import pandas as pd
from urllib.parse import urlencode
# FIN BLOQUE GENERADO CON IA (CLAUDE)

base = "https://www.worldathletics.org/competition/calendar-results"
cabeceras = {"User-Agent": "Mozilla/5.0 (proyecto ATD)"}


def get_dias_C(periodo): # Devuelve los parámetros del primer y último día en un formato homogéneo a partir del período de años
    if len(periodo) == 9:
        primerdia = f"{periodo[:4]}-01-01"
        ultimodia = f"{int(periodo[5:])+1}-01-01"
    elif len(periodo) == 4: # Un poco ineficiente pero bueno
        primerdia = f"{periodo}-01-01"
        ultimodia = ""f"{int(periodo)+1}-01-01"
    elif periodo == "":
        return None, None
    else:
        raise TypeError("Error: introduce el año o dos años (YYYY-YYYY).")
    return primerdia, ultimodia

def convertir_category(category):
    """
    Función para convertir las letras de la categoría al ID
    utilizado en la URL
    """
    category = category.upper()
    if category == "A":
        return 1
    elif category == "B":
        return 2
    elif category == "C":
        return 3
    elif category == "OW":
        return 4
    elif category == "GW":
        return 5
    elif category == "GL":
        return 6
    elif category == "E":
        return 7
    elif category == "F":
        return 8
    elif category == "D":
        return 9
    elif category == "G":
        return 10
    elif category == "DF":
        return 11
    elif category == "PRE2018":
        return 100

def construir_url_C(base, startDate=None, endDate=None, disciplineId=None, category=None, showOnlyResults=False):
    """
    Función para construir la URL de las competiciones según los parámetros indicados.
    year: año de las competiciones (opcional)
    disciplineId: id de la disciplina (opcional)
    rankingCategoryId: id de la categoría de ranking (opcional)
    showOnlyResults: si se quieren mostrar solo competiciones con resultados (opcional)
    """
    params = {}
    if startDate:
        params["startDate"] = startDate
    if endDate:
        params["endDate"] = endDate
    if disciplineId:
        params["disciplineId"] = disciplineId
    if category:
        rankingCategoryId = convertir_category(category)
        params["rankingCategoryId"] = rankingCategoryId
    if showOnlyResults:
        params["hideCompetitionsWithNoResults"] = "true"
    
    return base + "?" + urlencode(params)


def get_competitions(base, temporadas=None, disciplineId=None, category=None, country=None, showOnlyResults=False):
    """
    Función que devuelve las últimas competiciones de World Athletics según los parámetros indicados.
    year: año de las competiciones (opcional)
    disciplineId: id de la disciplina (opcional) ({1, 2, 3, 5, 6, 7})
    category: categoría de ranking (opcional)
    country: código del país (opcional) (tres letras, por ejemplo: ESP, USA, FRA)
    showOnlyResults: si se quieren mostrar solo competiciones con resultados (opcional)
    """

    startDate, endDate = get_dias_C(temporadas)

    url = construir_url_C(base, startDate, endDate, disciplineId, category, bool(showOnlyResults))
    competitions = []
    i = 0

    while True:
        offset = i * 100 # Calcular el offset para la paginación
        url_with_offset = url + f"&offset={offset}" # Actualizar URL
        response = requests.get(url_with_offset, headers=cabeceras, timeout=10)
        if response.status_code != 200: # Comprobación de errores en la respuesta
            print(f"Error al obtener la página {i+1}: {response.status_code}")
            break
        
        soup = BeautifulSoup(response.text, "html.parser")
        # BLOQUE GENERADO CON IA (CLAUDE): comprobación de si la tabla se genera con JavaScript (llevado del test anterior)
        script = soup.find("script", id="__NEXT_DATA__")
        if not script: # Comprobación de que existe el script con los datos
            print(f"No se encontró el script __NEXT_DATA__ en la página {i+1}")
            continue

        datos = json.loads(script.string)
        # FIN BLOQUE GENERADO CON IA (CLAUDE)
        competitions_list = datos["props"]["pageProps"]["initialEvents"]["results"] # Extraer la lista de competiciones del JSON
        if len(competitions_list) == 0:
            break

        competitions.extend(competitions_list)
        i += 1
    
    df_competitions = pd.DataFrame(competitions) # Crear un DataFrame a partir de la lista
    
    
    if df_competitions.empty is False:
    # BLOQUE GENERADO CON IA (CLAUDE): extracción del código de país de la columna "venue" y filtrado por país si se indica
        df_competitions["country_code"] = df_competitions["venue"].str.extract(r"\(([A-Z]{3})\)\s*$") # Creación de la columna "country_code"

        if country:
            df_competitions = df_competitions[df_competitions["country_code"] == country.upper()].reset_index() # Filtrado por país si se especifica en los parámetros
    # FIN BLOQUE GENERADO CON IA (CLAUDE)
        return df_competitions[["id", "name", "venue", "rankingCategory", "startDate", "endDate"]]

    if df_competitions.empty:
        print("Error: No se encontraron competiciones. Revísense los parámetros.") # Puede que el filtrado del país lo haya dejado vacío


# Programa
def inicializar_competitions():
    print("""Leyenda de disciplinas: 1=Combined Events, 2=Road Running, 3=Race Walking,
5=Track and Field, 6=Cross Country, 7=Mountain and Trail Running
--> Parámetros opcionales: si no se desea filtrar, pulsar Enter.\n""")

    temporadas = input("Años de las competiciones (opcional) (YYYY o YYYY-YYYY): ")
    disciplineId = input("ID de la disciplina (opcional) ({1, 2, 3, 5, 6, 7}): ")
    category = input("Categoría de ranking (opcional) (A, B, C, OW, GW, GL, E, F, D, G, DF, PRE2018): ")
    country = input("Código del país (opcional) (tres letras, por ejemplo: ESP, USA, FRA): ")
    showOnlyResults = input("¿Mostrar solo competiciones con resultados? (s/n): ").lower() == "s"

    return get_competitions(base, temporadas, disciplineId, category, country, showOnlyResults)

if __name__ == "__main__":
    inicializar_competitions()

def param_competitions():

    print("""Leyenda de disciplinas: 1=Combined Events, 2=Road Running, 3=Race Walking,
5=Track and Field, 6=Cross Country, 7=Mountain and Trail Running
--> Parámetros opcionales: si no se desea filtrar, pulsar Enter.\n""")

    try:
        while True:
            temporadas = input("Introduce las temporadas de las marcas (YYYY o YYYY-YYYY): ")
            if temporadas == "2026" or temporadas[:-4] == "2026":
                print("Selección incorrecta: 2026 no está completo. Elige hasta 2025")
            else:
                break
    except ValueError:
        print("Error: introduzca los años en el formato indicado.")
    while True:
        disciplineId = input("ID de la disciplina (opcional) ({1, 2, 3, 5, 6, 7}): ")
        if disciplineId in {"1", "2", "3", "5", "6", "7"}:
            break
        else:
            print("Error: Código de disciplina inválido. Vuelve a intentarlo.")
    category = input("Categoría de ranking (opcional) (A, B, C, OW, GW, GL, E, F, D, G, DF, PRE2018): ")
    while True:
        country = input("Código del país (opcional) (tres letras, por ejemplo: ESP, USA, FRA): ")
        if len(country) != 3 and country != "":
            print("Error: introduce un código de país válido (ver ISO 3166-1 alfa-3 si es necesario).")
        else:
            break
    showOnlyResults = input("¿Mostrar solo competiciones con resultados? (s/n): ").lower() == "s"

    try:
        return (base, temporadas, disciplineId, category, country, str(showOnlyResults))
    except AttributeError:
        print("Error: los parámetros son incorrectos o insuficientes.")