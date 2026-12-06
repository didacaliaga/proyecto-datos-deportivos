# Servidor General

#------------------------------------------------------------------------------
# INSTRUCCIONES
#------------------------------------------------------------------------------

# Leed todos los comentarios
# Dentro de los bloques de importaciones haced import de cada módulo que os haga falta para hacer scraping en vuestras páginas
# Para que funcione bien tendréis que tenerlos todos en la misma carpeta que este servidor, o bien
    # importarlos de este modo (ejemplo): import HÍPICA_FEI.RANKINGS_MUNDIALES.ranking_dressage
    # donde HÍPICA_FEI y RANKNIGS_MUNDIALES son la jerarquía de carpetas
# dentro de cada "if recibido == x":
    # usad las funciones de vuestros módulos para sacar la tabla, lo de los parámetros al cliente


from socket import *


# Bloque importaciones Atletismo
from configRecords import *
import funcionesAtletas
import funcionesCompetitions
import funcionesRecords
import struct
import pandas as pd

# Bloque importaciones FEI: filtrar_fei contiene los bloques de importación para las opciones de ranking y jjoo
import filtrar_fei 
import struct
import pandas as pd

# Bloque importaciones RFHE
import noticias_rfhe
import resultados_rfhe
import filtrado

# Bloque importaciones Wikipedia
import wikipedia

# Bloque importaciones ISU (import --> todos los módulos que necesitéis)
import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException, InvalidSessionIdException
from pprint import pprint
import re
import time
import json
import csv

from Programa_principal_competiciones_ISU import extraer_con_filtros_competiciones_ISU
from Programa_principal_ranking_internacional_ISU import extraer_con_filtros_ranking_ISU
from Programa_principal_deportistas_ISU import extraer_con_filtros_deportistas_ISU

# FIN BLOQUE IMPORTACIONES / FIN BLOQUE IMPORTACIONES / FIN BLOQUE IMPORTACIONES / FIN BLOQUE IMPORTACIONES / FIN BLOQUE IMPORTACIONES 

# Función auxiliar para enviar siempre con cabecera de 4 Bytes
def enviar(sock, texto):
    datos_bytes = texto.encode("utf-8")
    sock.sendall(struct.pack("!I", len(datos_bytes)) + datos_bytes)


socket_servidor = socket(AF_INET, SOCK_STREAM)
socket_servidor.bind(("", 10000))
socket_servidor.listen()
print("Servidor escuchando en el puerto 10000...")

# Diccionario guardar tablas por si acaso:
d = {}

while True:
    socket_conexion, direccion = socket_servidor.accept()
    recibido = socket_conexion.recv(8192).decode().rstrip("\r\n")

    partes = recibido.split(";")

# SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR / SOLICITAR 
    # Si se desea acabar la conexión TCP
    if partes[0] == "CERRAR_CONEXION":
        socket_conexion.close()
        socket_servidor.close()
        break

    #Si se solicita una tabla
    if partes[0] == "SOLICITAR":

# ------------------------------------------
# PRIMERA FASE: CONSULTAS DEPORTIVAS
# -------------------------------------

        # ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO 
        if partes[1] == "ATLETISMO":  # Parsing atletismo
            if partes[2] == "records": # Records
                params = partes[3:-1]
                respuesta = funcionesRecords.get_records(*params)

                # BLOQUE ENVÍO DATAFRAME
                datos_bytes = respuesta.to_json(orient="split").encode("utf-8")
                medida = struct.pack("!I", len(datos_bytes))
                socket_conexion.sendall(medida + datos_bytes)

            elif partes[2] == "competiciones":
                params = partes[3:-1]
                respuesta = funcionesCompetitions.get_competitions(*params)
                
                # BLOQUE ENVÍO DATAFRAME
                datos_bytes = respuesta.to_json(orient="split").encode("utf-8")
                medida = struct.pack("!I", len(datos_bytes))
                socket_conexion.sendall(medida + datos_bytes)

            elif partes[2] == "atletas":
                params = partes[3:-1]
                respuesta = funcionesAtletas.get_atletas(*params)
                                
                # BLOQUE ENVÍO DATAFRAME
                datos_bytes = respuesta.to_json(orient="split").encode("utf-8")
                medida = struct.pack("!I", len(datos_bytes))
                socket_conexion.sendall(medida + datos_bytes)
                
    # HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA HIPICA
        elif partes[1].upper() == "FEI":
            try:
                respuesta = "ERROR: Subcomando FEI no reconocido."

                if len(partes) >= 4 and partes[2] == "ranking":
                    params = [p for p in partes[4:-1] if p != ""]

                    if partes[3] == "salto":
                        respuesta = filtrar_fei.get_ranking_salto(*params)
                    elif partes[3] == "doma":
                        respuesta = filtrar_fei.get_ranking_doma(*params)
                    elif partes[3] == "concurso":
                        respuesta = filtrar_fei.get_ranking_concurso(*params)

                elif len(partes) >= 3 and partes[2] == "jjoo":
                    params = [p for p in partes[3:-1] if p != ""]
                    respuesta = filtrar_fei.get_jjoo(*params)

                if isinstance(respuesta, pd.DataFrame):
                    respuesta = respuesta.to_csv(index=False, sep=";")
                elif isinstance(respuesta, (list, dict)):
                    respuesta = pd.DataFrame(respuesta).to_csv(index=False, sep=";")
                elif respuesta is None:
                    respuesta = ""
                else:
                    respuesta = str(respuesta)

            except Exception as e:
                respuesta = f"ERROR en servidor FEI: {e}"

            datos_bytes = respuesta.encode("utf-8")
            medida = struct.pack("!I", len(datos_bytes))
            socket_conexion.sendall(medida + datos_bytes)
            
        # HÍPICA ESPAÑOLA - RFHE
        elif partes[1].upper() == "RFHE":

            # Comprobar que se ha indicado el tipo de consulta
            if len(partes) < 3:
                respuesta = "ERROR: falta indicar el tipo de consulta."

            # CONSULTA DE NOTICIAS
            elif partes[2].upper() == "NOTICIAS":

                # 1. Extraer las noticias
                datos_rfhe = noticias_rfhe.extraer_rfhe()

                # 2. Limpiar y filtrar las noticias
                datos_limpios = filtrado.filtrar_datos(datos_rfhe, noticias=True)

                # 3. Clasificar las noticias por disciplina
                if not datos_limpios.empty:
                    disciplinas = []

                    for titulo in datos_limpios["titulo"]:
                        disciplina = noticias_rfhe.detectar_disciplina(titulo)
                        disciplinas.append(disciplina)

                    datos_limpios["disciplina"] = disciplinas

                # 4. Obtener las disciplinas seleccionadas por el cliente
                disciplinas_elegidas = partes[3:]

                # 5. Filtrar por disciplina si no se han solicitado todas
                if not datos_limpios.empty:
                    if disciplinas_elegidas and disciplinas_elegidas[0].upper() != "TODAS":
                        datos_limpios = datos_limpios[datos_limpios["disciplina"].isin(disciplinas_elegidas)]

                # 6. Preparar la respuesta
                if datos_limpios.empty:
                    respuesta = "No se han encontrado noticias para las disciplinas seleccionadas."
                else:
                    respuesta = datos_limpios.to_csv(index=False, sep=";")

            # CONSULTA DE CALENDARIOS
            elif partes[2].upper() == "CALENDARIOS":

                # 1. Comprobar que se han recibido todos los datos
                if len(partes) < 5:
                    respuesta = "ERROR: faltan datos en la petición."

                else:
                    # 2. Obtener disciplina y año
                    disciplina = partes[3]

                    try:
                        anio = int(partes[4])

                        if anio <= 0:
                            respuesta = "ERROR: el año debe ser positivo."

                        elif disciplina not in resultados_rfhe.DISCIPLINAS:
                            respuesta = "ERROR: disciplina no válida."

                        else:
                            # 3. Obtener el código de la disciplina
                            codigo = resultados_rfhe.DISCIPLINAS[disciplina]

                            # 4. Extraer el calendario
                            resultados = resultados_rfhe.extraer_calendario_disciplina(
                                disciplina, codigo, anio
                            )

                            # 5. Convertir los resultados en DataFrame
                            datos = pd.DataFrame(resultados)

                            # 6. Limpiar los datos
                            datos_limpios = resultados_rfhe.filtrar_calendarios_rfhe(datos)

                            # 7. Preparar la respuesta
                            if datos_limpios.empty:
                                respuesta = "No se han encontrado concursos para la disciplina y el año seleccionados."
                            else:
                                respuesta = datos_limpios.to_csv(index=False, sep=";")

                    except ValueError:
                        respuesta = "ERROR: el año debe ser un número válido."

            else:
                respuesta = "ERROR: tipo de consulta RFHE no reconocido."

            # 8. Enviar la respuesta con el formato común del servidor
            datos_bytes = respuesta.encode("utf-8")
            medida = struct.pack("!I", len(datos_bytes))
            socket_conexion.sendall(medida + datos_bytes)

        # ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU / ISU 
        elif partes[1] == "PATINAJE":
            #Como partes (partes = recibido.split(";")) puede incluir números y Nonetypes que al juntarse en el string recibido se convierten en str, revertimos el efecto
            for i in range (len(partes)):
                if partes[i].isdigit():
                    partes[i]=int(partes[i])
                elif partes[i]=='None':
                    partes[i]=None

            try:
                #Partición en casos según la materia            
                if partes[2] == "Rankings":
                    #Extracción datos según filtros (Codificado en cadena str en formato CSV) 
                    #Como el CSV es un str (tal que 'atributo1;atributo2\n1fila1;2fila1\n1fila2...\n')se le puede aplicar encode
                    datos=extraer_con_filtros_ranking_ISU (partes[3:-1])
                
                elif partes[2] == "Competiciones":
                    #Extracción datos según filtros (Codificado en cadena str en formato CSV)
                    datos=extraer_con_filtros_competiciones_ISU (partes[3:-1])   

                elif partes[2] == "Deportistas":
                    #Extracción datos según filtros (Codificado en cadena str en formato JSON)
                    datos=extraer_con_filtros_deportistas_ISU (partes[3:-1])

            except Exception as error:
                datos='Ha habido un error en la extracción '+str(error)

            enviar(socket_conexion, datos)

        
                
# ------------------------------------------
# SEGUNDA FASE: CONSULTA COMPLEMENTARIA
# ------------------------------------------
        # WIKIPEDIA - MEDALLEROS
        elif partes[1].upper() == "WIKIPEDIA":

            # Comprobar el tipo de consulta
            if len(partes) < 4:
                respuesta = "ERROR: faltan datos en la petición."

            elif partes[2].upper() == "MEDALLERO":

                # Obtener el deporte solicitado
                deporte_medallero = partes[3].lower()

                if deporte_medallero == "hípica":
                    deporte_medallero = "hipica"

                # Comprobar que el deporte sea válido
                if deporte_medallero not in ["atletismo", "hipica", "patinaje"]:
                    respuesta = "ERROR: deporte no válido para el medallero."

                else:
                    # Extraer el medallero de Wikipedia
                    datos_medallero = wikipedia.extraer_medallero(deporte_medallero)

                    # Comprobar si se han encontrado datos
                    if datos_medallero.empty:
                        respuesta = "No se ha encontrado el medallero."
                    else:
                        # Convertir el DataFrame a CSV
                        respuesta = datos_medallero.to_csv(index=False, sep=";")

            else:
                respuesta = "ERROR: tipo de consulta de Wikipedia no reconocido."

            # Enviar la respuesta con el formato común del servidor
            datos_bytes = respuesta.encode("utf-8")
            medida = struct.pack("!I", len(datos_bytes))
            socket_conexion.sendall(medida + datos_bytes)

        else:
            enviar(socket_conexion, "ERROR: fuente no reconocida.")

    else:
        enviar(socket_conexion, "ERROR: comando no reconocido.")

    socket_conexion.close()