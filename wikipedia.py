# Librerías que vamos a utilizar
import re
import requests
import pandas as pd
from io import StringIO

# Identificación para acceder a Wikipedia
headers = {"User-Agent": "ProyectoAnalisisDeportivo/1.0"}

# Dirección de la API de Wikipedia
URL_API = "https://es.wikipedia.org/w/api.php"

# Títulos de las páginas de los tres deportes
paginas_deportes = {
    "atletismo": "Atletismo en los Juegos Olímpicos",
    "hipica": "Deportes ecuestres en los Juegos Olímpicos",
    "patinaje": "Patinaje artístico en los Juegos Olímpicos"
}

# --------------------------------------------------
# FUNCIÓN PARA LIMPIAR Y FILTRAR LOS MEDALLEROS
# --------------------------------------------------

def filtrar_medallero(tabla):

    # Hacemos una copia de la tabla para no modificar los datos originales
    datos_limpios = tabla.copy()

    # Eliminamos las filas completamente vacías
    datos_limpios = datos_limpios.dropna(how="all")

    # Eliminamos las filas que no tienen país
    # subset indica que solo queremos comprobar si la columna Pais está vacía
    datos_limpios = datos_limpios.dropna(subset=["Pais"])

    # Limpiamos los nombres de los países
    for i in range(len(datos_limpios)):
        
        pais = str(datos_limpios.loc[datos_limpios.index[i], "Pais"])
        
        # Eliminamos las referencias de Wikipedia, como [n 1]
        # La expresión regular busca cualquier texto que esté entre corchetes
        # y lo sustituye por un texto vacío
        pais = re.sub(r"\[.*?\]", "", pais)

        # Eliminamos espacios sobrantes
        pais = pais.strip()

        # Guardamos el nombre del país ya limpio en la tabla
        datos_limpios.loc[datos_limpios.index[i], "Pais"] = pais

    # Eliminamos filas que no corresponden a países 
    # El símbolo & funciona como AND al combinar condiciones de Pandas
    datos_limpios = datos_limpios[
        (datos_limpios["Pais"] != "") &
        (datos_limpios["Pais"].str.lower() != "total") &
        (datos_limpios["Pais"].str.lower() != "país")
    ]

    # Columnas que deben contener números enteros
    columnas_numericas = ["Posicion", "Oro", "Plata", "Bronce", "Total"]

    # Convertimos las columnas a números enteros
    for columna in columnas_numericas:

        # Primero convertimos los valores a números
        # coerce convierte en valores vacíos los datos que no puede interpretar
        datos_limpios[columna] = pd.to_numeric(
            datos_limpios[columna],
            errors="coerce"
        )

        # Eliminamos las filas que no tienen un valor numérico en esa columna
        datos_limpios = datos_limpios.dropna(subset=[columna])

        # Convertimos los valores a números enteros
        datos_limpios[columna] = datos_limpios[columna].astype(int)


    # Eliminamos países repetidos
    datos_limpios = datos_limpios.drop_duplicates(subset=["Pais"])

    # Ordenamos por número de medallas:
    # primero oro, después plata y finalmente bronce
    datos_limpios = datos_limpios.sort_values(
        by=["Oro", "Plata", "Bronce"],
        ascending=[False, False, False]
    )

    # Creamos una lista para guardar las posiciones
    posiciones = []
    
    # La primera posición empieza en 1
    posicion_actual = 1

    # Recorremos todos los países
    for i in range(len(datos_limpios)):
        # El primer país ocupa la posición 1
        if i == 0:
            posiciones.append(posicion_actual)
        else:
            # iloc permite acceder a una fila por su posición dentro de la tabla.
            # Por ejemplo, iloc[i - 1] obtiene la fila anterior
            # e iloc[i] obtiene la fila actual.
            fila_anterior = datos_limpios.iloc[i - 1]
            fila_actual = datos_limpios.iloc[i]

            # Comprobamos si ambos países tienen las mismas medallas
            if (
                fila_actual["Oro"] == fila_anterior["Oro"]
                and fila_actual["Plata"] == fila_anterior["Plata"]
                and fila_actual["Bronce"] == fila_anterior["Bronce"]
            ):
                # Si empatan, mantienen la misma posición
                posiciones.append(posicion_actual)

            else:
                # Si no empatan, avanzamos una posición
                posicion_actual += 1
                posiciones.append(posicion_actual)

    # Añadimos las posiciones calculadas a la tabla
    datos_limpios["Posicion"] = posiciones

    return datos_limpios
   
#
# --------------------------------------------------
# FUNCIÓN PARA EXTRAER EL MEDALLERO DE UN DEPORTE
# --------------------------------------------------

def extraer_medallero(deporte):

    # Comprobar que el deporte solicitado existe
    if deporte not in paginas_deportes:
        raise ValueError("Deporte no válido.")

    # Obtener la página de Wikipedia correspondiente
    pagina = paginas_deportes[deporte]

    try:

        # Parámetros que enviamos a la API de Wikipedia
        parametros = {
            "action": "parse",
            "page": pagina,
            "prop": "text",
            "format": "json",
            "formatversion": "2"
        }

        # Realizar la petición a la API
        respuesta = requests.get(URL_API, params=parametros, headers=headers, timeout=20)

        # Comprobar que la petición se ha realizado correctamente
        respuesta.raise_for_status()

        # Convertir la respuesta a JSON
        datos_api = respuesta.json()

        # Obtener el HTML de la página
        html = datos_api["parse"]["text"]

        # Extraer las tablas del HTML
        tablas = pd.read_html(StringIO(html))

        # Buscar la tabla del medallero
        tabla_medallero = None

        for df in tablas:

            columnas = " ".join([str(c) for c in df.columns]).lower()

            if ("país" in columnas or "nacionalidad" in columnas or "núcleo" in columnas) and "total" in columnas:

                tabla_medallero = df.copy()
                break

        # Comprobar si se ha encontrado el medallero
        if tabla_medallero is None:
            return pd.DataFrame()

        # Comprobar que la tabla tiene al menos seis columnas
        if len(tabla_medallero.columns) < 6:
            return pd.DataFrame()

        # Asignar nombres a las seis columnas principales
        tabla_medallero.columns = [
            "Posicion",
            "Pais",
            "Oro",
            "Plata",
            "Bronce",
            "Total"
        ] + list(tabla_medallero.columns[6:])

        # Aplicar la limpieza de los datos
        datos_limpios = filtrar_medallero(tabla_medallero)

        # Devolver el medallero limpio
        return datos_limpios

    except Exception as error:

        print("Error al extraer el medallero de", deporte, ":", error)

        return pd.DataFrame()
