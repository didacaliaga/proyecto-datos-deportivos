# Librerías que vamos a utilizar
import re
import requests
import pandas as pd
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def detectar_disciplina(titulo):

    titulo = str(titulo).lower()

    if "doma" in titulo:
        return "Doma clásica"

    elif "enganche" in titulo:
        return "Enganches"

    elif "concurso completo" in titulo:
        return "Concurso completo"

    elif "salto" in titulo or "obstáculos" in titulo:
        return "Salto"

    elif "raid" in titulo:
        return "Raid"

    elif "volteo" in titulo:
        return "Volteo"

    else:
        return "Otras"

def extraer_rfhe():

    print("\n====================================")
    print("EXTRACCIÓN HISTÓRICA DE NOTICIAS RFHE")
    print("====================================")

    URL_BASE = "https://rfhe.com/noticias/"
    cabeceras = {"User-Agent": "ProyectoAnalisisDeportivo/1.0"}

    noticias = []

    # Recorremos las 509 páginas del archivo
    for numero_pagina in range(1, 510):

        print("Consultando página:", numero_pagina)

        # Construimos la dirección de cada página
        # La primera página tiene una URL diferente al resto
        if numero_pagina == 1:
            url = URL_BASE
        else:
            url = URL_BASE + "page/" + str(numero_pagina) + "/"

        # Intentamos acceder a la página hasta tres veces
        # Esto permite recuperarnos de posibles fallos de conexión
        for intento in range(3):
            try:
                # Realizamos la petición a la página web
                respuesta = requests.get(url, headers=cabeceras, timeout=40)
                # Comprobamos que la respuesta no contiene errores HTTP
                respuesta.raise_for_status()
                break

            except requests.RequestException as error:
                # Mostramos el error producido durante la conexión
                print("Error en el intento", intento + 1, ":", error)

                # Si han fallado los tres intentos, detenemos la extracción
                if intento == 2:
                    raise Exception(
                        "No se pudo consultar la página "
                        + str(numero_pagina)
                    )

                time.sleep(2)

        # Interpretamos el código HTML recibido de la página
        # BeautifulSoup permite localizar los elementos que contienen las noticias
        soup = BeautifulSoup(respuesta.text, "html.parser")

        # Localizamos los titulares
        titulares = soup.find_all("h3")

        # Los tres primeros son elementos destacados,
        # no forman parte del listado histórico
        titulares = titulares[3:]

        for titular in titulares:

            # Buscamos el enlace asociado al titular
            enlace = titular.find("a")

            # Si no encontramos el enlace dentro del titular,
            # comprobamos si está incluido en una etiqueta superior
            if enlace is None:
                enlace = titular.find_parent("a")

            # Si el titular no tiene ningún enlace, lo descartamos
            if enlace is None:
                continue

            # Extraemos el título de la noticia y eliminamos espacios sobrantes
            titulo = titular.get_text(" ", strip=True)

            # Obtenemos el enlace completo de la noticia
            # urljoin transforma las direcciones relativas en direcciones completas
            enlace_noticia = urljoin(url, enlace.get("href", ""))

            # Localizamos el bloque HTML que contiene información de la noticia
            bloque = titular.parent

            # Subimos un nivel en la estructura HTML para intentar
            # obtener también la fecha y el texto descriptivo
            if bloque is not None and bloque.parent is not None:
                bloque = bloque.parent

            # Extraemos todo el texto del bloque y eliminamos espacios sobrantes
            texto = bloque.get_text(" ", strip=True) if bloque else ""
            
            # Buscamos una fecha con el formato día/mes/año
            fecha = re.search(r"\b\d{2}/\d{2}/\d{4}\b", texto)

            # Si encontramos una fecha, guardamos su valor
            # Si no aparece, dejamos el campo vacío (None)
            if fecha:
                fecha = fecha.group()
            else:
                fecha = None

            noticias.append({
                "titulo": titulo,
                "fecha": fecha,
                "texto": texto,
                "enlace": enlace_noticia,
                "fuente": "RFHE",
                "deporte": "Hípica"
            })

        # Esperamos un breve tiempo antes de consultar la siguiente página
        # para no realizar peticiones demasiado seguidas al servidor
        time.sleep(0.2)

    # Convertimos los resultados en un DataFrame
    df = pd.DataFrame(noticias)

    # Eliminamos noticias repetidas por su enlace
    if not df.empty:
        df = df.drop_duplicates(
            subset=["enlace"]
        )

    print("\n====================================")
    print("EXTRACCIÓN FINALIZADA")
    print("====================================")
    print("Noticias únicas:", len(df))
    print("Archivo guardado en datos_originales/noticias_rfhe.csv")

    return df
