#!/usr/bin/env python
# coding: utf-8

# # DEPORTISTAS ISU

# In[1]:


'''
##############
      0        Librerías
##############
''' 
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


# In[2]:


'''
##############
      0        Importaciones
##############
''' 

from Funciones_deportistas_ISU import establecer_filtros
from Funciones_deportistas_ISU import cargar_todos_deportistas
from Funciones_deportistas_ISU import obtener_uris_deportistas
from Funciones_deportistas_ISU import extraer_datos_deportista
from Funciones_deportistas_ISU import recuperar_anterior


# In[4]:


'''
##############
Código cliente PARTE 1 (Hasta recopilar las URIs)
##############
''' 
def parte_1_uris_deportistas_ISU():

    #Definir categorías
    categorias=['Men', 'Women']

    #Diccionario de uris 
    dict_uris={}

    for categoria in categorias:
        print(f'Extraemos la categoría {categoria}')

        #Establecemos conexión TCP y realizamos petición HTTP
        driver=webdriver.Chrome()
        driver.get('https://isu-skating.com/en/figure-skating/skaters/')
        print("Objeto driver creado")

        #INTRERACIÓN BOTÓN: aceptar cookies
        time.sleep(1) #Para dar tiempo a que aparezca botón
        boton_aceptar=driver.find_element(By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll")
        boton_aceptar.click()
        print("Cookies aceptadas")

        #Establecemos los filtros
        establecer_filtros(driver, categoria)
        print(f'Filtros establecidos. Ya podemos acceder a la tabla {categoria}')

        #Hacemos mostrar todos los deportistas
        cargar_todos_deportistas(driver)
        print(f'Hemos alcanzado todos los deportistas. Procedemos a guardar las URIs de cada uno')

        #Sacamos la lista de uris
        uris=obtener_uris_deportistas(driver)
        print(f'Uris guardadas. Categoría: {categoria}. Enlaces: {len(uris)}')

        #Guardar lista de uris en diccionario común
        dict_uris[categoria]=uris

        #Guardar lista de uris de categoría en archivo.json
        with open (f'URIs_deportistas_{categoria}.json', 'w', encoding='utf-8') as fichero:
            json.dump(uris, fichero, ensure_ascii=False, indent=4)

        driver.quit()

    #Devolver lista de URIS
    return dict_uris



'''
##############
Código cliente PARTE 2 (Desde obtener de cada URI la información) 
##############
'''

def  parte_2_extraer_deportistas_ISU(dict_uris):

    #Inicializar variables
    categorias=['Men', 'Women']
    uris_error={'Men': [], 'Women': []}

    #Establecemos conexión TCP
    driver=webdriver.Chrome()
    print(f'Conexión TCP establecida')

    #Decidir si recuperar datos o no
    recuperar=str(input(f'Comenzar desde 0: 0\nUsar datos de ejecuciones anteriores: ENTER\n'))
    if recuperar=='0':
        info_todos_deportistas={'Men': {},'Women': {}}
    else: 
        info_todos_deportistas=recuperar_anterior()


    #Para cada categoría
    for categoria in categorias:
        print(f'Extraemos la categoría {categoria}. Total de deportistas: {len(dict_uris[categoria])}')
        i=0 #OPCIONAL

        #Para cada enlace
        for uri in dict_uris[categoria]:

            #Si se comienza desde 0 o no se ha extraído todavía
            if recuperar=='0' or (recuperar=='' and uri not in info_todos_deportistas[categoria]):

                #Extraer datos
                try:
                    #Acceder a la uri
                    driver.get(uri)

                    #Extraer datos del deportista
                    datos_deportista=extraer_datos_deportista(driver)

                    #Guardar en el diccionario
                    info_todos_deportistas[categoria][uri]=datos_deportista
                    print(f'[{categoria}] {i}/{len(dict_uris[categoria])}. Extraído: {datos_deportista['Name']}')

                #Si da error porque se ha cerrado la sesión
                except InvalidSessionIdException:
                    print(f'Se ha perdido la conexión TCP. Volvemos a crearla')

                    #Guardar URI pendiente
                    uris_error[categoria].append(uri)

                    #Crear un nuevo navegador
                    driver=webdriver.Chrome()
                    print(f'Conexión creada. Añadimos este enlace a la lista de fallidos')

                #Si da otro error: se añade a lista
                except Exception as error: #Guarda la excepción en la variable error, que desaparece fuera del except
                    uris_error[categoria].append(uri)
                    print(f'Uri {uri} añadida a lista de errores por error {str(error)}')

                #Creación fichero parcial cada 50 inserciones o a final de categoría
                if len(info_todos_deportistas[categoria])%50==0 or dict_uris[categoria][-1]==uri:
                    with open(f'datos_deportistas_parcial.json', 'w', encoding='utf-8') as fichero:
                        json.dump(info_todos_deportistas, fichero, ensure_ascii=False, indent=4)
                    print(f'Guardado parcial: {len(info_todos_deportistas[categoria])} deportistas de {categoria}')

            i+=1 #OPCIONAL

    #Trato a URIs en uris_error
    print(f'\n-----------Comenzamos los reintentos-------------\n')            
    #Inicializar variables 
    uris_error_final={'Men': [], 'Women': []}

    #Realizar hasta tres intentos
    for categoria in categorias:
        for uri_error in uris_error[categoria]:
            #Incializar variables para URI
            intento=1
            extraido=False
            while intento<=3 and extraido==False:
                #Extraer datos
                try:
                    #Acceder a la uri
                    driver.get(uri_error)

                    #Extraer datos del deportista
                    datos_deportista=extraer_datos_deportista(driver)

                    #Guardar en el diccionario
                    info_todos_deportistas[categoria][uri_error]=datos_deportista

                    #Actualización variables
                    print(f'[{categoria}] Recuperado en intento {intento}: {datos_deportista["Name"]}')
                    extraido=True

                #Si da error porque se ha cerrado la sesión
                except InvalidSessionIdException:
                    print(f'Se ha perdido la conexión TCP. Volvemos a crearla')
                    driver=webdriver.Chrome()
                    print(f'Conexión creada. Añadimos este enlace a la lista de fallidos')
                    error=f'InvalidSessionIdException'
                    intento+=1

                #Otro error (Normalmente StaleElementError)
                except Exception as er:
                    #Actualización variables
                    error=str(er) 
                    print(f'[{categoria}] Intento {intento}/3 fallido: {uri_error}')
                    intento+=1

                #Creación fichero parcial cada 50 inserciones o final categoría
                if len(info_todos_deportistas[categoria])%50==0:
                    with open(f'datos_deportistas_parcial.json', 'w', encoding='utf-8') as fichero:
                        json.dump(info_todos_deportistas, fichero, ensure_ascii=False, indent=4)
                    print(f'Guardado parcial: {len(info_todos_deportistas[categoria])} deportistas de categoría {categoria}')

            #Si no se ha conseguido en 3 intentos
            if extraido==False:
                uris_error_final[categoria].append([uri_error, error]) #Se escribe str(error) porque, de lo contrario, no se puede pasar a JSON
                print(f'No ha sido posible obtener los datos de {uri_error}')



    #Actualizar por última vez los archivos parciales (por si perdiésemos los definitivos)
    with open(f'datos_deportistas_parcial.json', 'w', encoding='utf-8') as fichero:
        json.dump(info_todos_deportistas, fichero, ensure_ascii=False, indent=4)   

    with open(f'urls_errores.json', 'w', encoding='utf-8') as fichero:
        json.dump(uris_error_final, fichero, ensure_ascii=False, indent=4)  

    #Crear archivos definitivos
    if len(uris_error_final['Men'])==0 and len(uris_error_final['Women'])==0: #Si no quedan errores
        with open(f'datos_deportistas.json', 'w', encoding='utf-8') as fichero:
            json.dump(info_todos_deportistas, fichero, ensure_ascii=False, indent=4)   

    #Cerrar conexión
    driver.quit()

    #Devolver variable
    return info_todos_deportistas


# # Función de extracción

# In[5]:


def extraer_deportistas_ISU():
    #Escoge los filtros, muestra todos los deportistas y guarda los href de cada uno
    dict_uris=parte_1_uris_deportistas_ISU()

    #Abre cada href y extrae toda la información
    datos=parte_2_extraer_deportistas_ISU(dict_uris)

    return datos


# # Función de extracción con filtrado

# In[15]:


def extraer_con_filtros_deportistas_ISU (filtros):
    '''
     Filtros diponibles: - Categoría: Men / Women
                         - País: seleccionar solo los deportistas de un país concreto

    Recibe: filtros=[Categoría={None,'Men','Women'}, País={None,'Cod_país'}]

    Devuelve: los datos extraídos según los parámetros (En JSON)
    '''

    #Obtener datos
    datos=extraer_deportistas_ISU()

    #FILTRO CATEGORÍA
    if filtros[0]=='Men':
        datos=datos['Men']

    elif filtros[0]=='Women':
        datos=datos['Women']

    #FILTRO PAÍS
    pais=filtros[1]

    if pais is not None:
        copia=datos
        datos={}

        #Si hay filtro de categoría: hay un nivel menos (porque la categoría era una de las tuplas del original, y ahora es el diccionario completo)
        if filtros[0] in {'Men', 'Women'}: 
            '''
            La estructura queda:
            {'Name': 'Nombre APELLIDOS',
             'Music choices': [Canción SP, Canción FS],
             'General info': ['EN', 'Men', 'KAZ', 'Date of birth', '19.08.2007', 'Height', 'N/A', 'Place of birth', 'N/A', 'Hobbies', 'N/A'] por ejemplo,
             'Biography': [\'Biografía\'],
             'Results': [Tablas]}
            '''
            for url, dict_campos_info in copia.items(): #Para cada deportista
                if dict_campos_info['General info'][1]==filtros[1]: #Si es del país, añadir
                    datos[url]=dict_campos_info

        #Si no hay filtro de categoría
        else: 
            '''
            La estructura queda:
            {Men: {'Name': 'Nombre APELLIDOS',
                   'Music choices': [Canción SP, Canción FS],
                   'General info': ['EN', 'Men', 'KAZ', 'Date of birth', '19.08.2007', 'Height', 'N/A', 'Place of birth', 'N/A', 'Hobbies', 'N/A'] por ejemplo,
                   'Biography': [\'Biografía\'],
                   'Results': [Tablas]}},

             Women: ...
            '''
            for categoria, deportistas in copia.items(): #Para cada categoría
                datos[categoria]={}
                for url, dict_campos_info in deportistas.items(): #Para cada deportista
                    if dict_campos_info['General info'][1]==filtros[1]: #Si es del país, añadir
                        datos[categoria][url]=dict_campos_info
    #Pasar a JSON
    datos_json=json.dumps(datos, ensure_ascii=False, indent=4)

    #Devolver resultado
    return datos_json




# # Función de filtrado

# In[7]:


def pedir_parametros_deportistas_ISU():
    '''
    A través de inputs (donde en vez de devolver la palabra completa, por simplicidad se devuelve un número) consigue los filtros
    Convierte los inputs en la palabra correcta
    Los añade a una lista

    Filtros diponibles: - Categoría: Men / Women
                        - País: seleccionar solo los deportistas de un país concreto

    Devuelve: filtros=[Categoría={None,'Men','Women'}, País={None,'Cod_país'}]

    '''

    print(f'Vamos a escoger los filtros de la extracción. Si no se quiere escoger ese filtro, devolver \'None\'')

    #CATEGORÍA:
    #Escoger opción (según número)
    cat=-1
    while cat not in {'0', '1', 'None'}:

        if cat!=-1: #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        cat=str(input(f"Escoger categoría de la cual se quieren extraer los deportistas: \n"
                     f"Men: escribir 0 \n"
                     f"Women: escribir 1 \n"
                     f"No filtrar: escribir None"))    

    print('Se ha escogido', cat)

    #Dar valor original
    if cat=='0':
        cat='Men'
    elif cat=='1':
        cat='Women'
    else:
        cat=None

    #PAÍS:
    #Identificador
    pais=-1
    paises= {"AND", "ARG", "ARM", "AUS", "AUT", "AZE", "BEL", "BIH", "BLR", "BRA", "BUL", "CAN", "CHI", "CHN", "CRO", "CYP", "CZE", "DEN", "ECU", "EGY", "ESP", "EST","FIN", "FRA", "GBR", "GEO", "GER", "GRE","HKG", "HUN", "INA", "IND", "IRL", "ISL", "ISR", "ITA", "JPN", "KAZ", "KGZ", "KOR", "KUW", "LAT", "LIE", "LTU", "LUX", "MAR", "MAS", "MDA", "MEX", "MGL", "MKD", "MON", "NED", "NOR", "NZL","PER", "PHI", "POL", "POR", "PRK","ROU", "RSA", "RUS", "SGP", "SLO", "SRB", "SUI", "SVK", "SWE", "THA", "TKM", "TPE", "TUR", "UAE", "UKR", "USA", "UZB", "VIE", "AIN", "AIN1", "AIN2"}
    while pais not in paises and pais!='NONE':

        if pais!=-1: #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        pais=str(input(f"Escoger deportistas solamente de un país determinado: \n"
                       f"Escribir el código del país. Países disponibles: {paises}\n"
                       f"No filtrar: escribir None\n")).strip().upper()   

    #Dar valor original
    if pais=='NONE':
        pais=None

    print('Se ha escogido', pais)



    #AÑADIR A LISTA:
    return [cat, pais]

