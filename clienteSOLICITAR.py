# CLIENTE SOLICITAR TABLA

from socket import *


# BLOQUES DE IMPORTACIONES / BLOQUES DE IMPORTACIONES / BLOQUES DE IMPORTACIONES / BLOQUES DE IMPORTACIONES / BLOQUES DE IMPORTACIONES 

# Bloque Atletismo / Bloque Atletismo / Bloque Atletismo 
import pandas as pd
import configRecords
import programaGeneral
import struct
from io import StringIO

# Datos IP y puerto del servidor
IP_SERVIDOR = "localhost"
PUERTO = 10000

# Función auxiliar para asegurar que leemos exactamente N bytes del socket
def recibir_exacto(sock, n_bytes):
    '''
    Origen: como recv(nº bytes) recoge los bytes que hay disponibles en el buffer del socket del ordenador hasta llegar al número máximo.
    Por ejemplo: si hay 3000 bytes en el buffer y se ejecuta recv(1000), se devuelven los 1000 primeros
                si hay 500 bytes en el buffer y se ejecuta recv(1000), se devuelven los 500 que hay
    Si todavía no ha llegado el mensaje completo al buffer, al ejecutar recv, esta devuelve los únicos datos que tiene (que no son la totalidad). 
    Para evitar la pérdida de datos, se usa recibir_exacto

    Funcionamiento: 
    Mientras la longitud de los datos recibidos es menor a la total del mensaje, vuelve a ejecutar recv. 
    Cada paquete recibido por recv, lo añade al final del bytearray con 'extend'
    '''
    datos = bytearray() #Inicializar la variable como objeto byte
    while len(datos) < n_bytes: #Mientras el mensaje recibido no esté completo
        paquete = sock.recv(n_bytes - len(datos)) #Perdir otro paquete + Actualizar los bytes restantes
        if not paquete: #En caso de que la conexión TCP se haya cerrado antes de acabar, terminar forzosamente
            return None
        datos.extend(paquete) #Añadir al total de datos
    return bytes(datos) #Devolver los datos completos

def recibir_respuesta(sock):
    '''
    Lee cabecera de 4 bytes + cuerpo. Devuelve los bytes del cuerpo,
    o None si el servidor cerró la conexión sin responder.
    '''
    cabecera = recibir_exacto(sock, 4)
    if cabecera is None:
        return None
    medida_total = struct.unpack("!I", cabecera)[0]
    return recibir_exacto(sock, medida_total)

# Bloque Hípica FEI / Bloque Hípica FEI / Bloque Hípica FEI 
import fei_parametros
import struct
import pandas as pd
import io
from io import StringIO
import csv

# Bloque Hípica RFHE / Bloque Hípica RFHE / Bloque Hípica RFHE 
# Disciplinas disponibles para consultar noticias
disciplinas_noticias = [
    "Doma clásica",
    "Enganches",
    "Concurso completo",
    "Salto",
    "Raid",
    "Volteo",
    "Otras"
]

# Disciplinas disponibles para consultar calendarios
disciplinas_calendarios = [
            "Salto de obstáculos",
            "Doma clásica",
            "Concurso completo",
            "Raid",
            "Doma vaquera",
            "Enganches",
            "Volteo",
            "Horseball",
            "TREC",
            "Doma paralímpica"
]

# Bloque Wikipedia / Bloque Wikipedia / Bloque Wikipedia 
def consultar_medallero(deporte):

    # Crear una nueva conexión con el servidor
    socket_medallero = socket(AF_INET, SOCK_STREAM)
    socket_medallero.connect((IP_SERVIDOR, PUERTO))

    try:
        # Preparar y enviar la petición del medallero
        peticion = "SOLICITAR;WIKIPEDIA;MEDALLERO;" + deporte
        socket_medallero.sendall(peticion.encode("utf-8"))

        # Recibir la respuesta completa
        datos_bytes = recibir_respuesta(socket_medallero)

        if datos_bytes is None:
            return "ERROR: el servidor no ha respondido."

        return datos_bytes.decode("utf-8")

    finally:
        # Cerrar la conexión
        socket_medallero.close()


# Bloque ISU / Bloque ISU / Bloque ISU 
#Librerías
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

from Programa_principal_deportistas_ISU  import pedir_parametros_deportistas_ISU
from Programa_principal_ranking_internacional_ISU import pedir_parametros_ranking_ISU
from Programa_principal_competiciones_ISU import pedir_parametros_competiciones_ISU

from Funcion_general_parametros_ISU import funcion_general_parametros_ISU


# CONEXIÓN TCP / CONEXIÓN TCP / CONEXIÓN TCP / CONEXIÓN TCP / CONEXIÓN TCP / CONEXIÓN TCP / CONEXIÓN TCP / CONEXIÓN TCP 

# Datos IP y puerto del servidor
IP_SERVIDOR = "localhost"
PUERTO = 10000

# Creación del socket y conexión con el servidor
socket_cliente = socket(AF_INET, SOCK_STREAM)
socket_cliente.connect((IP_SERVIDOR, PUERTO))

print(f"-" * 33)
print(f"VISUALIZACIÓN DE DATOS DEPORTIVOS")
print(f"-" * 33)

print(f"""Federaciones disponibles:\n- FEI (Hípica internacional)\n- RFHE (Hípica nacional)
        - World Athletics (Atletismo internacional)\n- ISU (Patinaje artístico sobre hielo)
        - Wikipedia (complementario para medalleros)""")

#Comprobar que se quiera seguir en la conexión TCP
conexion=input(f'Desea extraer datos del servidor? (s/n): ').lower() == 's'

#Si no, cerrarla
if conexion == False:
    socket_cliente.close()

#Si se solicita información
else:    
    #Datos iniciales
    deporte = input("Elige una disciplina (atletismo, hípica, patinaje): ").upper() # PEDIR DEPORTE
    medalleros = input("¿Complementar con medalleros? (s/n): ").lower() == "s" # PEDIR MEDALLEROS

    # HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA HÍPICA
    if deporte == "HÍPICA":
        fed = input("Elige una federació de hípica (FEI, RFHE): ").upper()

        if fed == "FEI":
             # Preparar petición
            tupla = fei_parametros.param_objetos_fei()
            peticion = f"SOLICITAR;{fed};{';'.join(tupla)};{medalleros}".encode()
            print('La información sobre la petición a realizar es:', peticion)

            # Mandar petición
            socket_cliente.sendall(peticion)

            # Recibir datos
            datos_bytes = recibir_respuesta(socket_cliente)

            if datos_bytes is None:
                print("\nERROR: el servidor cerró la conexión sin responder.")
                print("Revisa la terminal del servidor: seguramente ha habido una excepción al procesar la petición.")
            else:
                texto = datos_bytes.decode('utf-8')

                if texto.startswith(("ERROR", "Error;", "Aviso;")):
                    print(texto)
                elif texto.strip() == "":
                    print("\nNo se han encontrado resultados con esos filtros.")
                else:
                    respuesta = pd.read_csv(StringIO(texto), sep=";")
                    print(respuesta)

        
        elif fed == "RFHE":
            # Elegir el tipo de consulta
            tipo = input("¿Qué deseas consultar? (NOTICIAS o CALENDARIOS): ").upper()

        # ------------------------------------------
        # RFHE - NOTICIAS
        # ------------------------------------------
            if tipo == "NOTICIAS":
            
                # 1. Mostrar las disciplinas disponibles
                print("\nDISCIPLINAS DISPONIBLES:")
                
                for i in range(len(disciplinas_noticias)):
                    print(i + 1, "-", disciplinas_noticias[i])

                print("0 - Todas las disciplinas")

                # 2. Pedir al usuario qué disciplinas quiere consultar
                while True:
                    seleccion = input("\nSelecciona una o varias disciplinas (separadas por comas): ")

                    try:
                        # Si elige 0, se consultarán todas las noticias
                        if seleccion.strip() == "0":
                            disciplinas_elegidas = ["TODAS"]
                            break

                        # Convertir los números introducidos en disciplinas
                        opciones = seleccion.split(",")
                        disciplinas_elegidas = []

                        for opcion in opciones:
                            numero = int(opcion.strip())

                            # Comprobar que el número corresponde a una disciplina
                            if 1 <= numero <= len(disciplinas_noticias):
                                disciplinas_elegidas.append(disciplinas_noticias[numero - 1])
                            else:
                                raise ValueError

                        break

                    except ValueError:
                        print("Selección no válida. Introduce números entre 1 y 7.")
                        print("También puedes introducir 0 para consultar todas.")

                # 3. Crear la petición con las disciplinas seleccionadas
                peticion = "SOLICITAR;RFHE;NOTICIAS;" + ";".join(disciplinas_elegidas)

                # 4. Enviar la petición al servidor
                socket_cliente.sendall(peticion.encode("utf-8"))

                # 5. Recibir los datos enviados por el servidor
                datos_bytes = recibir_respuesta(socket_cliente)
                
                if datos_bytes is None:
                    print("ERROR: el servidor no ha respondido.")

                else:
                    # 6. Decodificar la respuesta recibida
                    respuesta = datos_bytes.decode("utf-8")

                    # 7. Comprobar si se han encontrado noticias
                    if respuesta.startswith("ERROR") or respuesta.startswith("No se han encontrado"):
                        print("\n" + respuesta)
                    else:
                        # 8. Convertir los datos recibidos a un DataFrame
                        datos = pd.read_csv(StringIO(respuesta), sep=";")

                        # 9. Mostrar las noticias
                        print("\nNOTICIAS DE LA RFHE")
                        print(datos)

        # ------------------------------------------
        # RFHE - CALENDARIOS
        # ------------------------------------------
            elif tipo == "CALENDARIOS":

                # 1. Mostrar las disciplinas disponibles
                print("\nDISCIPLINAS DISPONIBLES:")

                for i in range(len(disciplinas_calendarios)):
                    print(i + 1, "-", disciplinas_calendarios[i])

                # 2. Pedir al usuario que seleccione una disciplina
                while True:
                    try:
                        seleccion = int(input("\nSelecciona una disciplina: "))

                        if 1 <= seleccion <= len(disciplinas_calendarios):
                            disciplina = disciplinas_calendarios[seleccion - 1]
                            break
                        else:
                            print("Selección no válida. Introduce un número entre 1 y 10.")

                    except ValueError:
                        print("Introduce un número válido.")

                # 3. Pedir el año que se quiere consultar
                while True:
                    try:
                        anio = int(input("\nIntroduce el año que quieres consultar: "))

                        if anio > 0:
                            break
                        else:
                            print("El año debe ser un número positivo.")

                    except ValueError:
                        print("Introduce un año válido.")

                # 4. Crear la petición con la disciplina y el año
                peticion = "SOLICITAR;RFHE;CALENDARIOS;" + disciplina + ";" + str(anio)

                # 5. Enviar la petición al servidor
                socket_cliente.sendall(peticion.encode("utf-8"))

                # 6. Recibir los datos enviados por el servidor
                datos_bytes = recibir_respuesta(socket_cliente)

                if datos_bytes is None:
                    print("ERROR: el servidor no ha respondido.")
                else:
                    # 7. Decodificar la respuesta recibida
                    respuesta = datos_bytes.decode("utf-8")

                    # 8. Comprobar si se ha producido un error o no hay concursos
                    if respuesta.startswith("ERROR"):
                        print("\n" + respuesta)

                    elif respuesta.startswith("No se han encontrado"):
                        print("\n" + respuesta)

                    else:
                        # 9. Convertir los datos recibidos a un DataFrame
                        datos = pd.read_csv(StringIO(respuesta), sep=";")

                        # 10. Mostrar los calendarios encontrados
                        print("\nCALENDARIOS DE LA RFHE")
                        print(datos)

            else:
                print("Tipo de consulta no válido.")

        else:
            print("Federación no reconocida.")


    # ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO ATLETISMO
    elif deporte == "ATLETISMO":
        #Preparar petición
        tupla = programaGeneral.param_objetos() # obtener parámetros
        peticion = f"SOLICITAR;{deporte};{';'.join(tupla)};{medalleros}".encode() # Estructura petición
        print(f'La información sobre la petición a realizar es:', peticion)

        #Mandar petición
        socket_cliente.send(peticion)
        
        #Recibir datos
        cabecera = recibir_exacto(socket_cliente, 4)
        if cabecera is None:
            print("No se ha podido encontrar resultados. Revísense los parámetros.")
        else:
            medida_total = struct.unpack("!I", cabecera)[0]
            
            datos_bytes = recibir_exacto(socket_cliente, medida_total)
            respuesta = pd.read_json(StringIO(datos_bytes.decode('utf-8')), orient='split')
            print(respuesta)


    # ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU ISU
    elif deporte == "PATINAJE":
        #Preparar petición
        tupla = funcion_general_parametros_ISU()
        #Convertir tupla en str (No usamos join porque puede contener elementos que no son str)
        tupla_str=''
        for elemento in tupla:
            tupla_str+=str(elemento)+';'
        tupla_str=tupla_str[:-1] #Eliminar el último ; sobrante
        
        peticion = f"SOLICITAR;{deporte};{tupla_str};{medalleros}".encode() # Estructura petición
        print(f'La información sobre la petición a realizar es:', peticion)

        #Mandar petición
        socket_cliente.sendall(peticion)

        #Recibir datos
        cabecera = recibir_exacto(socket_cliente, 4) #La cabecera debe ocupar 4 Bytes -> Se reciben los primeros 4 Bytes
        medida_total = struct.unpack("!I", cabecera)[0] #Se decodifica la cabecera
        
        datos_bytes = recibir_exacto(socket_cliente, medida_total) #Se reciben los medida_total primeros Bytes del buffer del socket

        #Decodificar respuesta
        if tupla[0] in {'Competiciones', 'Rankings'}: #A str formato CSV
            respuesta = datos_bytes.decode('utf-8')
            print(respuesta)
        else: #'Deportistas', a JSON
            respuesta = json.loads(datos_bytes.decode('utf-8'))
            print(respuesta)
    
    else:
        print("Deporte no reconocido.")

# --------------------------------------------------
# CONSULTA DEL MEDALLERO DE WIKIPEDIA
# --------------------------------------------------

    # Comprobar si el usuario ha solicitado complementar los datos con el medallero de Wikipedia
    if medalleros:

        # Relacionar el nombre del deporte del menú con el nombre
        # que utiliza el módulo de Wikipedia
        equivalencias = {
            "ATLETISMO": "atletismo",
            "HÍPICA": "hipica",
            "HIPICA": "hipica",
            "PATINAJE": "patinaje"
        }

        deporte_wikipedia = equivalencias.get(deporte)

        if deporte_wikipedia:

            # Solicitar el medallero correspondiente al deporte elegido
            respuesta = consultar_medallero(deporte_wikipedia)

            # Comprobar si el servidor ha devuelto un mensaje de error
            if respuesta.startswith("ERROR") or respuesta.startswith("No se ha encontrado"):
                print(respuesta)

            else:
                # Convertir los datos recibidos en un DataFrame
                datos_medallero = pd.read_csv(StringIO(respuesta), sep=";")

                # Mostrar el medallero
                print("\nMEDALLERO DE WIKIPEDIA")
                print(datos_medallero)


socket_cliente.close()
