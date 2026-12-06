# Importamos las librerías necesarias
import pandas as pd
import re
from datetime import datetime


# --------------------------------------------------
# 1. NORMALIZAR FECHAS
# --------------------------------------------------

def normalizar_fecha(fecha):

    # Comprobamos que el valor sea un texto
    # Si no lo es, devolvemos None (fecha vacía)
    if not isinstance(fecha, str):
        return None

    try:
        # Comprobamos que la fecha tenga un formato válido
        fecha = datetime.strptime(fecha.strip(), "%d/%m/%Y")

        # Devolvemos la fecha en formato día/mes/año
        return fecha.strftime("%d/%m/%Y")

    except ValueError:
        # Si la fecha no tiene un formato válido,
        # devolvemos None en lugar de provocar un error
        return None

# --------------------------------------------------
# 2. LIMPIEZA GENERAL DE LOS DATOS
# --------------------------------------------------

def limpiar_datos_generales(df):

    # Comprobamos que el DataFrame tenga datos
    if df is None or df.empty:
        print("No hay datos para filtrar")
        return pd.DataFrame()

    # Hacemos una copia para no modificar los datos originales
    df = df.copy()

    # Eliminamos las filas que están completamente vacías
    df = df.dropna(how="all")

    # Recorremos todas las columnas del DataFrame
    for columna in df.columns:
        # Comprobamos si la columna contiene textos
        if df[columna].dtype == "object":
            # Creamos una lista para guardar los textos limpios
            textos_limpios = []
            # Recorremos todos los valores de la columna
            for valor in df[columna]:
                # Si el valor es un texto, quitamos los espacios
                # que pueda tener al principio o al final
                if isinstance(valor, str):
                    textos_limpios.append(valor.strip())
                else:
                    # Si no es un texto, lo dejamos como está
                    textos_limpios.append(valor)

            # Sustituimos la columna original por la limpia
            df[columna] = textos_limpios

    return df

# --------------------------------------------------
# 3. LIMPIEZA ESPECÍFICA DE LAS NOTICIAS
# --------------------------------------------------

def limpiar_textos_noticias(df):

    # Comprobamos si existe la columna "texto"
    if "texto" in df.columns:

        # Creamos una lista para guardar los textos limpios
        textos_limpios = []

        # Recorremos todas las noticias
        for texto in df["texto"]:
            # Comprobamos que el contenido sea un texto
            if isinstance(texto, str):
                # Eliminamos expresiones y elementos innecesarios
                texto = texto.replace("Leer noticia", "")
                texto = texto.replace("[…]", "")
                texto = texto.replace("[...]", "")
                # Eliminamos la fecha del principio del texto,
                # ya que tenemos una columna específica para ella.
                texto = re.sub(r"^\d{2}/\d{2}/\d{4}\s*", "", texto)
                # Guardamos el texto después de limpiarlo
                textos_limpios.append(texto.strip())
            else:
                # Si no es un texto, conservamos el valor original
                textos_limpios.append(texto)

        # Actualizamos la columna con los textos limpios
        df["texto"] = textos_limpios

    # Comprobamos si existe la columna "fecha"
    if "fecha" in df.columns:
        # Creamos una lista para guardar las fechas normalizadas
        fechas_normalizadas = []
        # Recorremos todas las fechas
        for fecha in df["fecha"]:
            # Aplicamos la función que cambia el formato de fecha
            fechas_normalizadas.append(normalizar_fecha(fecha))
            
        # Sustituimos las fechas originales por las normalizadas
        df["fecha"] = fechas_normalizadas

        # Ordenamos las noticias por fecha, de más reciente a más antigua
        # Las noticias sin fecha se colocan al final
        df = df.sort_values(
            by="fecha", 
            # Indicamos a Pandas que interprete las fechas como fechas reales
            # en formato día/mes/año para poder ordenarlas cronológicamente.
            # Así evitamos que las ordene como simples textos.
            key=lambda columna: pd.to_datetime(
            columna, format="%d/%m/%Y", errors="coerce"
        ),
            ascending=False, 
            na_position="last"
        )

    return df

# --------------------------------------------------
# 4. ELIMINAR NOTICIAS DUPLICADAS
# --------------------------------------------------

def eliminar_duplicados_noticias(df):

    # Comprobamos si existe una columna con los enlaces
    if "enlace" in df.columns:
        # Eliminamos las noticias que tienen el mismo enlace
        # Así evitamos guardar varias veces la misma noticia
        df = df.drop_duplicates(subset=["enlace"])

    return df

# --------------------------------------------------
# 5. NORMALIZAR LOS NOMBRES DE LAS COLUMNAS
# --------------------------------------------------

def normalizar_columnas(df):

    # Creamos una lista para guardar los nuevos nombres
    nuevas_columnas = []

    # Recorremos los nombres de todas las columnas
    for nombre in df.columns:
        # Pasamos los nombres a minúsculas
        # y sustituimos los espacios por guiones bajos
        nombre_limpio = nombre.strip().lower().replace(" ", "_")
        # Guardamos el nombre ya normalizado
        nuevas_columnas.append(nombre_limpio)

    # Asignamos los nuevos nombres al DataFrame
    df.columns = nuevas_columnas

    return df

# --------------------------------------------------
# 6. FUNCIÓN PRINCIPAL DE FILTRADO
# --------------------------------------------------

def filtrar_datos(df, noticias=False):

    # Primero aplicamos la limpieza general
    df = limpiar_datos_generales(df)

    # Si no hay datos, devolvemos el DataFrame vacío
    if df.empty:
        return df

    # Si estamos filtrando noticias, aplicamos
    # también las operaciones específicas de estas
    if noticias:
        # Limpiamos el contenido y normalizamos las fechas
        df = limpiar_textos_noticias(df)
        # Eliminamos las noticias repetidas
        df = eliminar_duplicados_noticias(df)

    # Por último, normalizamos los nombres de las columnas
    df = normalizar_columnas(df)

    print("Filtrado terminado")

    return df
