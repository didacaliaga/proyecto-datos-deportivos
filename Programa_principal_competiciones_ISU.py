#!/usr/bin/env python
# coding: utf-8

# # COMPETICIONES ISU

# In[3]:


#Librerías
import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
import time
import json

#Recuperamos las funciones de otros directorios
from Funciones_competiciones_ISU import inicio_de_conexion
from Funciones_competiciones_ISU import establecer_filtros
from Funciones_competiciones_ISU import encontrar_enlaces
from Funciones_competiciones_ISU import guardar_urls
from Funciones_competiciones_ISU import buscar_info_tabulada
from Funciones_competiciones_ISU import tipo_enlace_competi
from Funciones_competiciones_ISU import encontrar_enlace_resultados
from Funciones_competiciones_ISU import extraer_informacion
from Funciones_competiciones_ISU import escoger_2_categoria
from Funciones_competiciones_ISU import guardar_resultados
from Funciones_competiciones_ISU import filtrado_competiciones


# # Función de scrapping

# In[4]:


#Función principal
def extraccion_competiciones ():
    '''
    Ejemplo del resultado: 
    informacion_competiciones = {'URL_competicion_1': {'Type': 1,'Men': [['RK', 'NAME', 'NATION', 'POINTS', 'SP', 'FS', 'SP points', 'FS points'],
                                                                         ['1', 'Deportista A', 'ESP', '245.50', '...', '...', '...', '...'],
                                                                         ['2', 'Deportista B', 'USA', '230.20', '...', '...', '...', '...']],
                                                                 'Women': [['RK', 'NAME', 'NATION', 'POINTS', 'SP', 'FS', 'SP points', 'FS points'],
                                                                           ['1', 'Deportista C', 'JPN', '220.75', '...', '...', '...', '...']]},

                                  'URL_competicion_2': {'Type': 2,'Junior Men': [['RK', 'NAME', 'NATION', 'POINTS', 'SP', 'FS', 'SP points', 'FS points'],
                                                                                   ['1', 'Deportista D', 'FRA', '190.45', '...', '...', '...', '...']]
                                                                    'Junior Women': [...]}}
    '''
    #Importar librerías, crear conexión TCP y aceptar cookies
    driver=inicio_de_conexion()

    #Establecer los filtros de búsqueda en el navegador
    establecer_filtros(driver)

    #Margen para la recarga
    time.sleep(0.5)

    #Crear lista de URLs a explorar
    urls=encontrar_enlaces(driver)

    #Guardar copia de las URLs en archivo
    guardar_urls(urls)

    #Inicializo variables    
    informacion_competiciones={}
    '''
    Estructura:
    {URL : {'Type': 1 o 2, 
            'Categoría 1': [],
            'Categoria 2': []
            }
    }
    '''

    enlaces_pairs=[]
    enlaces_fallidos=[]
    no_segunda_categoria=[]

    #Para cada URL
    for enlace_competi in urls:
        driver.get(enlace_competi)

        #Encontrar y abrir URL resultados
        enlace_resultados=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: encontrar_enlace_resultados(driver))
        driver.get(enlace_resultados)
        print("URL:", driver.current_url)

        #Clasificar
        try:
            tipo=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d:tipo_enlace_competi(driver))

            #Competiciones Men/ Women
            if tipo==1:
                #Extraer primero resultados Men
                res_men=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: extraer_informacion(driver))

                #Ahora Women
                #Escoger opción en desplegable
                women=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d:escoger_2_categoria(driver))

                #Si no se ha podido realizar operación (debería poderse, en todas las competiciones hay dos categorías aunque luego no haya resultados)
                if women!=1:
                    no_segunda_categoria.append(driver.current_url)
                    res_women=[]

                #Todo ok: extraer resultados
                else:
                    res_women=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: extraer_informacion(driver))

                #Juntar resultados
                informacion_competiciones[enlace_competi]={'Type': 1, 'Men': res_men, 'Women': res_women}    

            #Competiciones Junior Men / Junior Women
            if tipo==2:
                #Extraer primero resultados Junior Men
                res_jmen=extraer_informacion(driver)

                #Ahora Junior Women
                #Escoger opción en desplegable
                jwomen=escoger_2_categoria(driver)

                #Si no se ha podido realizar operación (debería poderse, en todas las competiciones hay dos categorías aunque luego no haya resultados)
                if jwomen!=1:
                    no_segunda_categoria.append(driver.current_url)
                    res_jwomen=[]

                #Todo ok: extraer resultados
                else:
                    res_jwomen=extraer_informacion(driver)

                #Juntar resultados
                informacion_competiciones[enlace_competi]={'Type': 2, 'Junior Men': res_jmen, 'Junior Women': res_jwomen}

            #Competiciones Pairs / Junior Pairs   
            if tipo==3: #Solamente se mete en una lista por si se quiere comprobar luego que se han estudiado todos los enlcaes
                enlaces_pairs.append(driver.current_url)

        #Copmpeticiones no clasificadas / tipo None
        except TimeoutException:
            enlaces_fallidos.append(driver.current_url)

    #Comprobaciones
    print('Enlaces no accesibles', enlaces_fallidos) #SÍ: APARECE UN ENLACE QUE CORRESPONDE A UNA COMPETICIÓN SIN RESULTADOS
    print('Enlaces modalidad pairs', enlaces_pairs) #SÍ. APARECE UNA ÚNICA COMEPETICIÓN QUE CORRESPONDE A LA MODALIDAD PAIRS
    print('Resultado', informacion_competiciones) #SÍ. TIENE LA ESTRUCTURA QUE BUSCAMOS

    #Filtrado
    #Competiciones:
    informacion_competiciones=filtrado_competiciones(informacion_competiciones)

    #Resultados
    driver.quit()
    print(f'Hemos terminado')
    return informacion_competiciones, enlaces_fallidos, enlaces_pairs, no_segunda_categoria


# # Función de extracción con filtrado

# In[5]:


#Función secundaria
def eliminar_competis_y_categorías_vacías(datos):
    for url, datos_competi in list(datos.items()): #Lo convertimos en una lista para no eliminar claves mientras se itera el diccionario

        #Eliminar categorías sin deportistas
        for k, v in list(datos_competi.items()):
            if k!='Type' and v==[]:
                del datos[url][k]

        #Eliminar competiciones sin categorías
        if len(datos[url])==1:
            del datos[url]
    return datos


# In[6]:


def extraer_con_filtros_competiciones_ISU (filtros):
    '''
    Filtros disponibles:
    Competiciones: (CSV): - Categoría / tipo competición:  Men-Women / Junior Men-Junior Women
                          - Deportista: coger resultados de un solo deportista
                          - País: escoger resultados de deportistas der un solo país
                          - Puntos mínimos: escoger actuaciones de deportistas que hayan obtenido una cantidad mínima de puntos
                          - Puestos: escoger solamente los n puestos más altos de cada competició

    Recibe: filtros=[Categoría={None, 'Men-Women', 'Junior Men-Junior Women'},
                        Deportista={None, 'Nombre APELLIDO'},
                        País={None, 'Cod_país'},
                        Puntos mínimos={None, Número entero},
                        Puestos={None, Número entero positivo}]

    Devuelve: los datos extraídos según los parámetros (En CSV)

    '''
    #Separar en variables por claridad
    categoria=filtros[0]
    deportista=filtros[1]
    pais=filtros[2]
    pts=filtros[3]
    pos=filtros[4]

    #CATEGORÍAS
    if categoria==None:
        #Llamar a función principal
        datos=extraccion_competiciones()[0]

    elif categoria=='Men-Women':
        #Llamar a función principal
        copia=extraccion_competiciones()[0]
        datos={}

        #Quedarnos solo con las competiciones de ese tipo
        for url, datos_competi in copia.items():
            if datos_competi['Type']==1:
                datos[url]=datos_competi

    else:
        #Llamar a función principal
        copia=extraccion_competiciones()[0]
        datos={}

        #Quedarnos solo con las competiciones de ese tipo
        for url, datos_competi in copia.items():
            if datos_competi['Type']==2:
                datos[url]=datos_competi

    #Eliminar las cabeceras de los datos
    for url, datos_competi in datos.items():
        for k, v in datos_competi.items():
            if k!='Type' and v!=[]:
                datos[url][k]=v[1:]

    #DEPORTISTA
    if deportista!=None:
        #Coger filas con el código_país
        copia=datos
        datos={}

        #Paso 1:Recorrer cada una de las filas del diccionario
        #Para explorar los resultados de cada competición
        for url, datos_competi in copia.items(): 
            datos[url]={'Type':copia[url]['Type']} #Añadir competición (Sin resultados, solo el tipo)

            #Para explorar los resultados de cada categoría
            for k, v in datos_competi.items(): 
                if k!='Type':
                    datos[url][k]=[] #Añadir categoría (resultados vacíos)

                    #Recorrer cada fila de resultados 
                    for fila in v: 
                        if fila[1]==deportista:
                            datos[url][k].append(fila) #Añadir resultado de deportista con ese nombre

        #Paso 2: Eliminar categorías y competiciones vacías
        datos=eliminar_competis_y_categorías_vacías(datos)

    #PAÍS
    if pais!=None:
        #Coger filas con el código_país
        copia=datos
        datos={}

        #Paso 1: Recorrer cada una de las filas del diccionario
        #Para explorar los resultados de cada competición
        for url, datos_competi in copia.items(): 
            datos[url]={'Type':copia[url]['Type']} #Añadir competición (Sin resultados, solo el tipo)

            #Para explorar los resultados de cada categoría
            for k, v in datos_competi.items(): 
                if k!='Type':
                    datos[url][k]=[] #Añadir categoría (resultados vacíos)

                    #Recorrer cada fila de resultados
                    for fila in v: 
                        if fila[2]==pais:
                            datos[url][k].append(fila) #Añadir resultado de deportista del país

        #Paso 2: Eliminar categorías y competiciones vacías
        datos=eliminar_competis_y_categorías_vacías(datos)

    #PUNTOS MÍNIMOS
    if pts!=None:
        #Coger filas con el código de ranking menor a ese
        copia=datos
        datos={}

        #Paso 1:Recorrer cada una de las filas del diccionario
        #Para explorar los resultados de cada competición
        for url, datos_competi in copia.items(): 
            datos[url]={'Type':copia[url]['Type']} #Añadir competición (Sin resultados, solo el tipo)

            #Para explorar los resultados de cada categoría
            for k, v in datos_competi.items(): 
                if k!='Type':
                    datos[url][k]=[] #Añadir categoría (resultados vacíos)

                    #Recorrer cada fila de resultados 
                    for fila in v: 
                        #Si el puesto es lo suficientemente alto
                        if float(fila[3])>=pts:
                            datos[url][k].append(fila) #Añadir resultado de deportista


        #Paso 2: Eliminar categorías y competiciones vacías
        datos=eliminar_competis_y_categorías_vacías(datos)

    #PUESTOS
    if pos!=None:
        #Coger filas con el código de ranking menor a ese
        copia=datos
        datos={}

        #Paso 1: Recorrer cada una de las filas del diccionario
        #Para explorar los resultados de cada competición
        for url, datos_competi in copia.items(): 
            datos[url]={'Type':copia[url]['Type']} #Añadir competición (Sin resultados, solo el tipo)

            #Para explorar los resultados de cada categoría
            for k, v in datos_competi.items(): 
                if k!='Type':
                    datos[url][k]=[] #Añadir categoría (resultados vacíos)

                    #Recorrer cada fila de resultados
                    for fila in v: 
                        #Si el puesto es lo suficientemente alto
                        if int(fila[0])<=pos:
                            datos[url][k].append(fila) #Añadir resultado de deportista
                        else: 
                            break
        #Paso 2: A a priori no hace falta porque todas las competiciones tienen al menos un puesto -> No deja ninguna competición sin contenido. Pero si se usan otros filtros puede que sí ocurra.        
        datos=eliminar_competis_y_categorías_vacías(datos)

    #Convertir datos a CSV
    #Guardar resultados en documentos 
    guardar_resultados(datos)

    #Guardar en variable
    with open('competiciones_25_26.csv', 'r', encoding='utf-8-sig') as archivo:
        contenido_csv = archivo.read()

    #Devolver datos
    return contenido_csv


# # Función de filtrado

# In[7]:


def pedir_parametros_competiciones_ISU():
    '''
    A través de inputs (donde en vez de devolver la palabra completa, por simplicidad se devuelve un número) consigue los filtros
    Convierte los inputs en la palabra correcta
    Los añade a una lista

    Filtros disponibles:
    Competiciones: (CSV): - Categoría / tipo competición:  Men-Women / Junior Men-Junior Women
                          - Deportista: coger resultados de un solo deportista
                          - País: escoger resultados de deportistas der un solo país
                          - Puntos mínimos: escoger actuaciones de deportistas que hayan obtenido una cantidad mínima de puntos
                          - Puestos: escoger solamente los n puestos más altos de cada competición

    Devuelve:  filtros=[Categoría={None, 'Men-Women', 'Junior Men-Junior Women'},
                        Deportista={None, 'Nombre APELLIDO'},
                        País={None, 'Cod_país'},
                        Puntos mínimos={None, Número entero},
                        Puestos={None, Número entero positivo}]  

    '''

    print(f'Vamos a escoger los filtros de la extracción. Si no se quiere escoger el filtro, devolver \'None\'')

    #CATEGORÍA:
    #Escoger opción (según número)
    cat=-1
    while cat not in {'0', '1', 'None'}:

        if cat!=-1: #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        cat=str(input(f"Escoger categoría de la cual se quieren extraer las competiciones: \n"
                     f"Men-Women: escribir 0 \n"
                     f"Junior Men-Junior Women: escribir 1 \n"
                     f"No filtrar: escribir None"))    

    print('Se ha escogido', cat)

    #Dar valor original
    if cat=='0':
        cat='Men-Women'
    elif cat=='1':
        cat='Junior Men-Junior Women'
    else:
        cat=None

    #PAÍS
    #Identificador
    pais=-1
    paises= {"AND", "ARG", "ARM", "AUS", "AUT", "AZE", "BEL", "BIH", "BLR", "BRA", "BUL", "CAN", "CHI", "CHN", "CRO", "CYP", "CZE", "DEN", "ECU", "EGY", "ESP", "EST","FIN", "FRA", "GBR", "GEO", "GER", "GRE","HKG", "HUN", "INA", "IND", "IRL", "ISL", "ISR", "ITA", "JPN", "KAZ", "KGZ", "KOR", "KUW", "LAT", "LIE", "LTU", "LUX", "MAR", "MAS", "MDA", "MEX", "MGL", "MKD", "MON", "NED", "NOR", "NZL","PER", "PHI", "POL", "POR", "PRK","ROU", "RSA", "RUS", "SGP", "SLO", "SRB", "SUI", "SVK", "SWE", "THA", "TKM", "TPE", "TUR", "UAE", "UKR", "USA", "UZB", "VIE", "AIN", "AIN1", "AIN2"}
    while pais not in paises and pais!='NONE':

        if pais!=-1: #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        pais=str(input(f"Escoger rankings solamente de deportistas de un país determinado: \n"
                     f"Escribir el código del país. Países disponibles: {paises}\n"
                     f"No filtrar: escribir None\n")).strip().upper()   

    #Dar valor original
    if pais=='NONE':
        pais=None

    print('Se ha escogido', pais)


    #NOMBRE:
    #Escribir nombre
    deportista=' '

    while deportista==' ':

        if deportista!=' ': #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        nombre=str(input(f"Escoger el nombre del deportista del cual se quieren obtener resultados: \n"
                     f"Escribir el nombre de pila. Ejemplo: \'Ilia\'"
                     f"No filtrar: escribir None")).strip()

        if nombre=='None': 
            deportista=None
            break

        apellido=str(input(f"Escoger el apellido del deportista del cual se quieren obtener resultados: \n"
                     f"Escribir el apellido. Ejemplo: \'Malinin\'")).strip().upper()

        deportista=nombre+' '+apellido

    print('Se ha escogido', deportista)

    #PUNTOS:
    #Escoger número
    pts=''
    while not (pts.isdigit() or pts=='None'):

        if pts!='': #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        pts=str(input(f"Escoger actuaciones que reciban una puntuación mayor a n puntos (solo números enteros): \n"
                     f"Escribir el límite inferior (puntuación mínima):\n"
                     f"No filtrar: escribir None")) 

    #Dar valor original
    if pts=='None':
        pts=None
    else:
        pts=int(pts)

    print('Se ha escogido', pts)

    #PUESTOS:
    #Dar número
    pos=''
    while not (pos.isdigit() or pos=='None'):

        if pos!='': #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        pos=str(input(f"Escoger subconjunto de los n mejores puestos: \n"
                     f"Escribir el límite superior (Por ejemplo: 3 para extraer los mejores 3 puestos)"
                     f"No filtrar: escribir None"))    

    #Dar valor original
    if pos=='None':
        pos=None
    else:
        pos=int(pos)

    print('Se ha escogido', pos)

    #AÑADIR A LISTA:
    return [cat, deportista, pais, pts, pos]

