# Importamos las librerías que necesitamos
import requests
import pandas as pd
import urllib3

from datetime import datetime
from io import StringIO

# --------------------------------------------------
# 1. CONFIGURACIÓN INICIAL
# --------------------------------------------------

# Desactivamos el aviso del certificado HTTPS de CB Servicios.
# Lo hacemos porque estamos utilizando verify=False para
# poder acceder a la página.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# Diccionario con las disciplinas y sus códigos.
DISCIPLINAS = {
    "Salto de obstáculos": "A01",
    "Doma clásica": "A02",
    "Concurso completo": "A03",
    "Raid": "A05",
    "Doma vaquera": "A07",
    "Enganches": "A06",
    "Volteo": "A09",
    "Horseball": "A11",
    "TREC": "A10",
    "Doma paralímpica": "A23"
}

# Dirección común de CB Servicios.
URL_BASE = (
    "https://www.cbservicios.net/Magic94Scripts/"
    "mgrqispi94.dll?APPNAME=CBRFHE&PRGNAME=RFHETMP98&ARGUMENTS=-"
)

# --------------------------------------------------
# 2. FUNCIÓN PARA IDENTIFICAR EL ESTADO DEL CONCURSO
# --------------------------------------------------

def detectar_estado(texto):

    # Pasamos el texto a minúsculas para facilitar la búsqueda.
    texto = str(texto).lower()

    # Comprobamos si el concurso tiene algún estado especial.
    if "suspendido" in texto:
        return "Suspendido"

    elif "aplazado" in texto:
        return "Aplazado"

    elif "cancelado" in texto or "anulado" in texto:
        return "Cancelado"

    else:
        return "Programado"

# --------------------------------------------------
# 3. FUNCIÓN PARA EXTRAER UNA DISCIPLINA Y UN AÑO
# --------------------------------------------------

def extraer_calendario_disciplina(disciplina, codigo, anio):

    print("\n-----------------------------------")
    print("EXTRAYENDO:", disciplina, "-", anio)
    print("-----------------------------------")

    # Construimos la dirección del calendario.
    # Para el año actual (2026) no hace falta añadir el año.
    # Para los años anteriores sí.
    if anio == datetime.now().year:
        url = URL_BASE + codigo
    else:
        url = URL_BASE + codigo + ",-A" + str(anio)

    # Simulamos el acceso desde un navegador.
    cabeceras = {"User-Agent": "AnalisisHipica/5.0"}

    try:

        # Descargamos la página del calendario.
        respuesta = requests.get(url, headers=cabeceras, timeout=30, verify=False)

        respuesta.raise_for_status()

        print("Conexión correcta")
        print("Código HTTP:", respuesta.status_code)

        # Leemos las tablas que contiene la página.
        tablas = pd.read_html(StringIO(respuesta.text))

        # Aquí guardaremos los concursos encontrados.
        resultados = []

        # Recorremos todas las tablas de la página.
        for tabla in tablas:

            # Convertimos la tabla en una lista normal.
            # Así podemos acceder a sus filas y columnas
            # utilizando posiciones.
            filas = tabla.values.tolist()

            # Buscamos la fila donde aparecen los encabezados.
            fila_encabezado = None

            for numero_fila in range(len(filas)):

                fila = filas[numero_fila]

                # Convertimos los valores de la fila a texto.
                valores = []

                for valor in fila:
                    valores.append(str(valor).strip().lower())

                # Comprobamos si encontramos los encabezados.
                if (
                    "fecha" in valores
                    and "categoria" in valores
                    and "concurso" in valores
                    and "provincia" in valores
                    and "localidad" in valores
                ):

                    fila_encabezado = numero_fila

                    # Guardamos la posición de cada columna.
                    posicion_fecha = valores.index("fecha")
                    posicion_categoria = valores.index("categoria")
                    posicion_concurso = valores.index("concurso")
                    posicion_provincia = valores.index("provincia")
                    posicion_localidad = valores.index("localidad")

                    break

            # Si no encontramos los encabezados,
            # pasamos a la siguiente tabla.
            if fila_encabezado is None:
                continue

            # Recorremos las filas que contienen los concursos.
            for numero_fila in range(fila_encabezado + 1, len(filas)):

                fila = filas[numero_fila]

                # Extraemos los datos de cada columna.
                fecha = fila[posicion_fecha]
                categoria = fila[posicion_categoria]
                concurso = fila[posicion_concurso]
                provincia = fila[posicion_provincia]
                localidad = fila[posicion_localidad]

                # Convertimos los datos a texto y quitamos espacios.
                fecha = str(fecha).strip()
                categoria = str(categoria).strip()
                concurso = str(concurso).strip()
                provincia = str(provincia).strip()
                localidad = str(localidad).strip()

                # Si la fecha está vacía, no guardamos la fila.
                if fecha.lower() == "nan" or fecha == "":
                    continue

                # Evitamos guardar encabezados repetidos.
                if fecha.lower() == "fecha":
                    continue

                # Detectamos el estado del concurso.
                texto_estado = categoria + " " + concurso
                estado = detectar_estado(texto_estado)

                # Guardamos los datos del concurso.
                resultados.append({
                    "fecha": fecha,
                    "anio": anio,
                    "disciplina": disciplina,
                    "categoria": categoria,
                    "concurso": concurso,
                    "provincia": provincia,
                    "localidad": localidad,
                    "estado": estado
                })

        print("Concursos encontrados:", len(resultados))

        return resultados

    except Exception as error:

        # Mostramos el error si falla la extracción.
        print("Error al extraer", disciplina, anio)
        print("Motivo:", error)

        return []

# --------------------------------------------------
# 4. FUNCIÓN PARA FILTRAR LOS CALENDARIOS RFHE
# --------------------------------------------------
def filtrar_calendarios_rfhe(datos):

    # Si no hay datos, devolvemos una tabla vacía.
    if datos.empty:
        return datos

    # Hacemos una copia para no modificar los datos originales.
    datos_limpios = datos.copy()

    # Eliminamos las filas completamente vacías.
    datos_limpios = datos_limpios.dropna(how="all")

    # Nos quedamos únicamente con las fechas completas.
    # Por ejemplo: 09/01/2026.
    # Así descartamos los intervalos de días como 09-11.
    datos_limpios = datos_limpios[datos_limpios["fecha"].astype(str).str.contains("/", na=False)]

    # Eliminamos posibles concursos duplicados.
    datos_limpios = datos_limpios.drop_duplicates( subset=["fecha", "disciplina", "concurso", "provincia", "localidad"])

    # Devolvemos los datos limpios.
    return datos_limpios