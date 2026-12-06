"""
Scraping de World Athletics: atletas
Diseño de funciones para crear el programa de scraping
"""

# ANOTACIONES DE USO PERSONAL

# Categorías que cambian en el diseño del subdominio (en orden):
"""
tipo de lista:
    - toplists (buscar por temporada)
        al final de todo --> año:
            - 2026 p.e.
    - all-time-toplists (buscar por intervalo de tiempo)
        --> firstDay y lastDay ya forman parte de los parámetros (query)
disciplina:
    - sprints (50-500 metres)
    - middlelong (600-10000 metres + steeplechase)
    - hurdles
    - jumps
    - throws
    - road-running
    - race-walks
    - combined-events
    - relays
disciplina concreta: está claro
/all: y punto
género:
    - women
    - men
categoría de edad:
    - senior
    - u20
    - u18"""
# Query (?)
# Argumentos
    # Toplists
"""
    regionType=
        - world
        - area
            region=
                - continentes
        - countries
            region=
                - esp, fra
        - country-group
            region=
                - (son muchas para nombrarlas)
    
    timing=
        - electronic
        - hand
        - all
    
    windReading=
        - regular
        - irregular
        - (etc.)
    
    page=
        - (cada una con 100 atletas máximo)
        
    bestResultsOnly=
        - true (solo sale la mejor marca de un atleta en concreto)
        - false (un atleta puede salir varias veces con marcas distintas)
    
    maxResultsByCountry=all
    
    eventId=
        - ?
    
    ageCategory=
        - (lo mismo que en la categoría de edad)"""
    # All time toplists
"""
    Exactamente iguales + firstDay y lastDay (YYYY-MM-DD)"""

# Por motivos de simplicidad vamos a usar All Time Toplists (se pueden mirar seasons de la misma forma)
# Argumentos que hacen overlap en el subdominio y el query:

# 1. categoría de edad, 2. evento

# ESTRUCTURA FINAL URL
# https://worldathletics.org/records/all-time-toplists/{EVENTO}/{SUPERFICIE}/all/{GENERO}/{CAT.EDAD}?regionType={TIPOREGION}
# [&region={REGION}]&timing={TIMING}&windReading={WINDREADING}&bestResultsOnly={PUESESO}&firstDay={PRIMERDIA}
# &lastDay={ULTIMODIA}&maxResultsByCountry=all&ageCategory={CAT.EDAD}&page={PAGINA}

import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urlencode, urljoin, quote

base = "https://worldathletics.org/records/all-time-toplists/"
cabeceras = {"User-Agent": "Mozilla/5.0 (proyecto ATD)"}

def get_dias_A(periodo): # Devuelve los parámetros del primer y último día en un formato homogéneo a partir del período de años
    if len(periodo) == 9:
        primerdia = f"{periodo[:4]}-01-01"
        ultimodia = f"{int(periodo[5:])+1}-01-01"
    elif len(periodo) == 4: # Un poco ineficiente pero bueno
        primerdia = f"{periodo}-01-01"
        ultimodia = f"{int(periodo)+1}-01-01"
    else:
        raise TypeError("Error: introduce el año o dos años (YYYY-YYYY).")
    return primerdia, ultimodia

def construir_url_A(base, evento, prueba, genero, firstDay, lastDay, catedad="senior", tiporegion="world", region=None, timing="electronic", windreading="regular", bRO=True):
    # Construcción del query
    params = {}
    params["regionType"] = tiporegion
    if region is not None:
        params["region"] = quote(region) # si region es null -> world, si no saca el pais
    params["timing"] = timing # por defecto
    params["windReading"] = windreading # por defecto
    if bRO:
        params["bestResultsOnly"] = "true"
    else: 
        params["bestResultsOnly"] = "false" # ineficiente pero no calaba lo de hacer str(bRO)
    params["maxResultsByCountry"] = "all"
    params["ageCategory"] = catedad
    params["firstDay"] = firstDay
    params["lastDay"] = lastDay

    path = [evento, prueba, "all", genero, catedad] # construcción del subdominio
    for i in range(4):
        path[i] += "/"

    for elem in path:
        base = urljoin(base, elem)

    return base + "?" + urlencode(params) # se le añade todo el query



def get_atletas(base, evento, prueba, genero, temporadas, catedad, region, bro):
    
    primerdia, ultimodia = get_dias_A(temporadas) # sacar los parámetros firstDay y lastDay
    
    if region == "":
        url = construir_url_A(base, evento, prueba, genero, primerdia, ultimodia, catedad, bRO=bool(bro)) # si no hay un país
    else:
        url = construir_url_A(base, evento, prueba, genero, primerdia, ultimodia, catedad, bRO=bool(bro), tiporegion="countries", region=region) # si lo hay
    atletas = []
    i = 0

    while True:
        url_paginado = url + f"&page={i+1}"
        response = requests.get(url_paginado, headers=cabeceras, timeout=10) # recoger el url
        if response.status_code != 200: # algo sale mal
            print(f"Error al obtener la página {i+1}: {response.status_code}")
            break
        
        soup = BeautifulSoup(response.content, "html.parser") # parsear
        tabla = soup.find("table")
        if tabla is None: # no hay tabla
            print(f"No se encontró la tabla en la página {i+1}")
            break
        
        lista_intermedia = [] # una lista para cada página
        
        filas = tabla.find_all("tr") # encontrar filas
        for fila in filas:
            columnas = fila.find_all("td") # encontrar columnas (valores)
            fila = []
            for columna in columnas:
                fila.append(columna.text.strip()) # append texto de las columnas
            lista_intermedia.append(fila) # añadir fila entera a la lista intermedia

        lista_intermedia.pop(0) # sacar la fila vacía del principio
        atletas.extend(lista_intermedia) # añadir a la lista general
        i += 1

    df_atletas = pd.DataFrame(atletas) # crear dataframe
    if df_atletas.empty: # si el dataframe estuviera vacío, raise excepción
        raise Exception("No se han encontrado atletas para este evento. Revísense los parámetros.")
    else:
        df_atletas.columns = ["Rank", "Mark", "WIND", "Competitor", "DOB", "Nat", "Pos", " ", "Venue", "Date", "ResultScore"] # añadir labels
        df_atletas = df_atletas.drop(columns = [" "]) # sacar la columna vacía
        return df_atletas

# PROGRAMA

st = "-short-track"
mh = "-metres-hurdles"
rw = "-race-walk"
catalogo_pruebas = {
    "sprints": ["50-metres", "55-metres", "60-metres", "100-metres", "200-metres", "200-metres"+st, "300-metres",
                "300-metres"+st, "400-metres", "400-metres-short-track", "500-metres-short-track"],
     "middlelong": ["600-metres", "600-metres"+st, "800-metres", "800-metres"+st, "1000-metres", "1000-metres"+st, "1500-metres",
                    "1500-metres"+st, "one-mile", "one-mile"+st, "2000-metres", "2000-metres"+st, "3000-metres", "3000-metres"+st,
                    "two-miles", "two-miles"+st, "5000-metres", "5000-metres"+st, "10000-metres", "2000-metres-steeplechase",
                    "3000-metres-steeplechase"],
    "hurdles": ["50"+mh, "55"+mh, "60"+mh, "100"+mh, "400"+mh],
    "jumps": ["high-jump", "pole-vault", "long-jump", "triple-jump"],
    "throws": ["shot-put", "discus-throw", "hammer-throw", "javelin-throw"],
    "road-running": ["1-mile-road", "5-kilometres", "10-kilometres", "15-kilometres", "10-miles-road", "20-kilometres",
                     "half-marathon", "marathon"],
    "race-walks": ["3000-metres"+rw, "3000-metres"+rw+st, "5000-metres"+rw, "5000-metres"+rw+st, "5-kilometres"+rw, "10000-metres"+rw,
                   "10-kilometres"+rw, "20000-metres"+rw, "20-kilometres"+rw, "half-marathon"+rw, "35-kilometres"+rw, "marathon"+rw,
                   "50-kilometres"+rw, ""],
    "combined-events": ["decathlon", "heptathlon-short-track", "heptathlon", "pentathlon-short-track"],
    "relays": ["4x100-metres-relay", "4x200-metres-relay", "4x200-metres-relay"+st, "4x400-metres-relay", "4x400-metres-relay"+st,
               "4x800-metres-relay", "4x800-metres-relay"+st, "4x1500-metres-relay"]
} 

def inicializar_atletas():
    genero = input("Género (men / women): ")
    print("Eventos disponibles: sprints, middlelong, hurdles, jumps, throws, road-running, race-walks, combined-events, relays")
    evento = input("Introduce el evento: ")
    if evento == "combined-events": # esta separación es necesaria porque los hombres y las mujeres no comparten las mismas
        if genero == "men": # disciplinas en cuanto a combined-events
            print(f"Pruebas de combined-events (men): {', '.join(catalogo_pruebas[evento][:2])}")
        else:
            print(f"Pruebas de combined-events (women): {', '.join(catalogo_pruebas[evento][2:])}")
    else:
        print(f"Pruebas de este evento: {', '.join(catalogo_pruebas[evento])}")
    prueba = input("Elige una prueba: ")
    if evento == "hurdles":
        if prueba == "100-metres-hurdles":
            if genero == "men":
                prueba = "110-metres-hurdles"
    temporadas = input("Introduce las temporadas de las marcas (YYYY o YYYY-YYYY): ")
    catedad = input("Introduce la categoría de edad (senior, u18, u20): ")
    region = input("Introduce la nacionalidad del atleta (países: esp, usa, jpn, jam / mundo: Enter): ")
    bro = input("Solo mejores resultados (una marca por atleta) (s/n): ").lower() == "s"

    df_atletas = get_atletas(base, evento, prueba, genero, temporadas, catedad, region, bro)
    return df_atletas

if __name__ == "__main__":
    inicializar_atletas()

def param_atletas():
    genero = input("Género (men / women): ")
    print("Eventos disponibles: sprints, middlelong, hurdles, jumps, throws, road-running, race-walks, combined-events, relays")
    evento = input("Introduce el evento: ")
    if evento == "combined-events": # esta separación es necesaria porque los hombres y las mujeres no comparten las mismas
        if genero == "men": # disciplinas en cuanto a combined-events
            print(f"Pruebas de combined-events (men): {', '.join(catalogo_pruebas[evento][:2])}")
        else:
            print(f"Pruebas de combined-events (women): {', '.join(catalogo_pruebas[evento][2:])}")
    else:
        print(f"Pruebas de este evento: {', '.join(catalogo_pruebas[evento])}")
    prueba = input("Elige una prueba: ")
    if evento == "hurdles":
        if prueba == "100-metres-hurdles":
            if genero == "men":
                prueba = "110-metres-hurdles"
    
    try:
        while True:
            temporadas = input("Introduce las temporadas de las marcas (YYYY o YYYY-YYYY): ")
            if temporadas == "2026" or temporadas[:-4] == "2026":
                print("Selección incorrecta: 2026 no está completo. Elige hasta 2025")
            else:
                break
    except ValueError:
        print("Error: introduzca los años en el formato indicado.")
    catedad = input("Introduce la categoría de edad (senior, u18, u20): ")
    while True:
        region = input("Introduce la nacionalidad del atleta (países: esp, usa, jpn, jam / mundo: Enter): ")
        if len(region) != 3 and region != "":
            print("Error: introduce un código de país válido (ver ISO 3166-1 alfa-3 si es necesario).")
        else:
            break
    bro = input("Solo mejores resultados (una marca por atleta) (s/n): ").lower() == "s"

    try:
        return (base, evento, prueba, genero, temporadas, catedad, region, str(bro))
    except AttributeError:
        print("Error: los atributos son incorrectos o insuficientes.")