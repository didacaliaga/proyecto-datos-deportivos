# FUNCIONES DE SCRAPING DE RECORDS (POR EVENTO)
# Hecho mayoritariamente con Claude

import json
# INICIO BLOQUE GENERADO POR IA (librería para incluir sugerencias si falla un input de teclado)
import difflib
# FIN BLOQUE GENERADO POR IA
import requests
import pandas as pd
from bs4 import BeautifulSoup

try:
    from configRecords import LLAVE_API # esta es mi llave api personal para utilizar el programa. Más instrucciones en configRecords.py
except ImportError:
    print("ImportError: para consultar los records se necesita de una llave API. Si esta no se ha proporcionado aún, contactar con el autor del módulo (Dídac Aliaga Codina)")
    LLAVE_API = "hello" # provisional

# CREAR ARCHIVO CONFIGRECORDS.PY PARA LO DE LA LLAVE API

url_records = "https://worldathletics.org/records/by-discipline/sprints/100-metres/all/men" # url estándar para sacar la petición
cabeceras = {"User-Agent": "Mozilla/5.0 (proyecto ATD)", "Content-Type": "application/json", # cabeceras (se necesita una llave api)
           "x-api-key": f"{LLAVE_API}"}
url = "https://graphql-prod-4897.edge.aws.worldathletics.org/graphql" # url de la petición que tiene todos los datos de las tablas

# INICIO BLOQUE GENERADO POR IA (bloque del query sugerido por Claude. Extraído MANUALMENTE des de la web con DevTools en Google Chrome)
query = """query getRecordsDetailByDiscipline($eventId: Int!) {
  getRecordsDetailByDiscipline(eventId: $eventId) {
    ageCategory
    items {
      category
      performance
      wind
      setIndoor
      competitor { name country birthDate urlSlug }
      country
      venue
      date
    }
  }
}""" # query de la petición

# CONTINUACIÓN BLOQUE GENERADO CON IA
def get_records(event_id): # parsea las tablas con requests y BeautifulSoup y devuelve un dataframe
    payload = {
        "operationName": "getRecordsDetailByDiscipline",
        "variables": {"eventId": str(event_id)},   # cómo lo envia el navegador
        "query": query,
    }
    r = requests.post(url, json=payload, headers=cabeceras, timeout=10) # la petición es de tipo post
    if r.status_code != 200:
        print(f"Error {r.status_code} con eventId {event_id}")
        return pd.DataFrame()

# FIN BLOQUE GENERADO POR IA (el tratado del json para extraer los datos se ha redactado manualmente)
    try:
        grupos = r.json()["data"]["getRecordsDetailByDiscipline"] # recoge los detalles de los records ordenados por disciplina
    except (KeyError, TypeError): # devuelve un dataframe vacío si hay algún error con el event_id
        print(f"Estructura inesperada con eventId {event_id}: {r.text[:200]}")
        return pd.DataFrame()

    filas = []
    for grupo in grupos:
        for it in grupo["items"]:
            filas.append({
                "ageCategory": grupo["ageCategory"],
                "category": it["category"],
                "performance": it["performance"],
                "wind": it["wind"],
                "indoor": it["setIndoor"],
                "athlete": it["competitor"]["name"] if it["competitor"] else None,
                "athlete_country": it["country"],
                "venue": it["venue"],
                "date": it["date"],
            })
    return pd.DataFrame(filas) # creación del dataframe

# INICIO BLOQUE GENERADO CON IA (funciones para el catálogo del que se selecciona el event_id y para buscar el event_id)
def construir_catalogo(): # consigue el json del cual se obtienen los filtros necesarios para buscar el id del evento
    r = requests.get(url_records, headers=cabeceras, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__") # comprueba que realmente es un json (una tabla configurada con javascript)
    if not script:
        raise RuntimeError("No se ha encontrado __NEXT_DATA__ en la página de records")
    try:
        generes = json.loads(script.string)["props"]["pageProps"]["disciplines"]
    except KeyError as e:
        raise RuntimeError(f"Estructura inesperada: falta la llave {e}")

    files = []
    for g in generes:
        for tipus in g["disciplineTypes"]:
            for ev in tipus["disciplines"]:
                files.append({
                    "genero": g["gender"],
                    "grupo": tipus["urlSlug"],     # p. ej. "sprints"
                    "disciplina": ev["name"],      # p. ej. "100 Metres"
                    "slug": ev["urlSlug"],         # p. ej. "100-metres"
                    "eventId": ev["eventId"],
                })
    return pd.DataFrame(files)

def buscar_event_id(catalogo, genero, grupo, disciplina): # busca el id del evento dentro de la petición a partir de los parámetros
    base = catalogo[(catalogo["genero"] == genero.strip().lower()) &
                    (catalogo["grupo"] == grupo.strip().lower())]
    d = disciplina.strip().lower()
    resultados = base[(base["disciplina"].str.lower() == d) |
                    (base["slug"].str.lower() == d)]
    if len(resultados) == 1:
        return int(resultados.iloc[0]["eventId"])

    sugerencias = difflib.get_close_matches(d, base["slug"].tolist(), n=3, cutoff=0.5) # esto se puede quitar
    raise ValueError(f"No se ha encontrado '{disciplina}' en {genero}/{grupo}. "
                     f"Quizá querías: {sugerencias}")
# FIN BLOQUE GENERADO POR IA (CLAUDE)

def inicializar_records():

    catalogo = construir_catalogo()

    genero = input("Género (men / women / mixed): ").strip().lower()
    grups = sorted(catalogo[catalogo["genero"] == genero]["grupo"].unique())

    print("Grupos disponibles:", ', '.join(grups))
    grup = input("Grup: ").strip().lower()
    base = catalogo[(catalogo["genero"] == genero) & (catalogo["grupo"] == grup)]
    
    print("Disciplinas disponibles:", ", ".join(base["slug"]))
    disciplina = input("Disciplina: ")
    event_id = buscar_event_id(catalogo, genero, grup, disciplina)
    df = (get_records(event_id))
    if df.empty:
        return "No se ha podido obtener los records. Vuelve a intentarlo más tarde."
    else:
        return df

if __name__ == "__main__":
    inicializar_records()


# Función alternativa sockets
def param_records():
    catalogo = construir_catalogo()
    genero = input("Género (men / women / mixed): ")
    grups = sorted(catalogo[catalogo["genero"] == genero]["grupo"].unique())
    
    print("Grupos disponibles:", ', '.join(grups))
    grup = input("Grup: ").strip().lower()
    base = catalogo[(catalogo["genero"] == genero) & (catalogo["grupo"] == grup)]
        
    print("Disciplinas disponibles:", ", ".join(base["slug"]))
    disciplina = input("Disciplina: ")
    
    try:
        return buscar_event_id(catalogo, genero, grup, disciplina)
    except AttributeError:
        print("Error: los parámetros son insuficientes o incorrectos.")

