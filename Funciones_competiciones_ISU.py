#!/usr/bin/env python
# coding: utf-8

# In[1]:


#Librerías
import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
import time
import json
import csv


# In[3]:


def inicio_de_conexion ():

    '''
    ##############
          0        Establecer conexión TCP
    ##############
    '''

    #Establecimiento de conexión
    driver=webdriver.Chrome()
    print(f'Conexión TCP establecida')

    #Petición de adquisición de los datos de esta URI
    driver.get('https://isu-skating.com/en/figure-skating/events/?month=All&season=2025%2F2026')
    print(f'Petición GET realizada')

    #Maximización de la ventana (en caso de no hacerlo, los filtros no caben en la ventana y quedan ocultos)
    driver.maximize_window() 
    print(f'Ventana maximizada')

    #INTRERACIÓN BOTÓN: aceptar cookies
    time.sleep(1) #Para dar tiempo a que aparezca botón
    boton_aceptar=driver.find_element(By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll")
    boton_aceptar.click()
    print(f'Cookies aceptadas')

    #Resultado
    return driver


# In[4]:


def establecer_filtros(driver):
    '''
    ##############
          1        Establecer filtros de búsqueda (Seleccionamos las competiciones ISU porque son las que tienen un formato de resultados común)
    ##############
    '''
    #Abrir desplegable filtros
    abrir_filtros=driver.find_elements(By.TAG_NAME, 'button')
    for elemento in abrir_filtros:
        if elemento.text=='Filters':
            abrir_filtros=elemento
            abrir_filtros.click()
            print(f'Menú de filtros desplegado')
            break

    #Escoger filtro 'all'
    filtro_all=driver.find_element(By.ID, 'isu-events')
    filtro_all.click()
    print(f'Se ha clicado el filtro \'ISU Events\'')

    #Confirmar cambios

    #Función encontrar
    def encontrar_aplicar_filtros(driver):
        aplicar_filtros=driver.find_elements(By.TAG_NAME, 'span')
        for elemento in aplicar_filtros:
            if elemento.get_attribute('data-hover')=='Apply Filters':
                aplicar_filtros=elemento
                return aplicar_filtros
                print(f'Cambios en los filtros aplicados')

    #Encontrar y clicar
    aplicar_filtros=WebDriverWait(driver, timeout=10).until(lambda d: encontrar_aplicar_filtros(driver))
    aplicar_filtros.click()
    print(f'Cambios en los filtros aplicados')


# In[5]:


def encontrar_enlaces(driver):
    '''
    ##############
          2        Encontrar enlaces de competiciones
    ##############
    '''
    from pprint import pprint
    #Encontrar uris
    a=driver.find_elements(By.TAG_NAME, 'a') #El elemento View More que permite ver la web de la competición concreta (a partir de su href) es de etiqueta <a>.

    urls=[]

    for elemento in a:
        if elemento.get_attribute('title')=='View More': #Filtro para saber que es un View More
            urls.append(elemento.get_attribute('href'))

    print(f'Urls de cada competición guardadas. Hay {len(urls)} enlaces')
    return urls


# In[6]:


def guardar_urls(urls):
    #Guardamos las URLs
    with open ('URLs_competiciones_25-26.json', 'w', encoding='utf-8') as fichero:
        json.dump(urls, fichero)
    print(f'URLs competiciones 25-26 guardadas en fichero')


# In[7]:


'''
##############
      3        Abrir enlaces resultados
##############
'''

#Definición inicial de la función (para extraer la información de un enlace)    
def buscar_info_tabulada(driver):
    info_tabla_html=driver.find_element(By.TAG_NAME, 'table')
    contenido_tabla=[] #Contiene info de una tabla

    for fila in info_tabla_html.find_elements(By.TAG_NAME, 'tr'):
        l_fila=[] #Contiene info de una fila de una tabla

        for atributo in fila.find_elements(By.TAG_NAME, 'th'):
            l_fila.append(atributo.text) 
        for dato in fila.find_elements(By.TAG_NAME, 'td'):
            #Tablas secundarias de cada deportista: (Tablas hechas con etiquetas div. Están completas dentro de una etiqueta td. Es decir, la propia tabla es commo si fuera una fila más de la tabla principal, solo que a td se le añade el atributo colspan)
            if dato.get_attribute('colspan')=="8":
                tabla_secundaria=dato.find_elements(By.TAG_NAME, 'div')
                for elemento in tabla_secundaria:
                    if 'w-1/3' in elemento.get_attribute('class').split() and 'text-center' in elemento.get_attribute('class').split() and elemento.get_attribute('textContent')!='Points':
                        contenido_tabla[-1].append(elemento.get_attribute('textContent')) #Digo que se añada a la última lista porque esta tabla se evalua de forma independiente a la tabla principal, justo después de extraer los datos de la columna. De esta forma, ya se ha inicializado l_fila a [] (Se añadiría una fila/elemento aparte para los puntos si lo intentamos añadir como en el caso común, añadiendo l_fila a la lista de contenido_tabla 

                #Filas comunes 
            else:
                l_fila.append(dato.text)
        if l_fila!=[]:
            contenido_tabla.append(l_fila) #Añadir fila a info de tablas
    return contenido_tabla


#Definición función: encontrar tipo de enlace/competición
'''
Tipos de competiciones:
     1- Men / Women en el desplegable de resultados
     2- Junior Men / Junior Women en el desplegable de resultados
     3- Pairs / Junior Pairs en el desplegable de resultados (no estudiamos esta modalidad en el proyecto)
     None - No se ha conseguido clasificar (se guarda en una lista)
'''
def tipo_enlace_competi(driver):
    #Encontrar desplegable opciones
    opciones=driver.find_elements(By.TAG_NAME, 'button')
    for elemento in opciones:
        for hijo in elemento.find_elements(By.TAG_NAME, 'span'):

            #Devolver opción coincidencia
            if hijo.text=='Men':
                return 1
            elif hijo.text=='Junior Men':
                return 2
            elif hijo.text=='Pairs':
                return 3
    return None #Si no se ha encontrado ninguna coincidencia


#Función seleccionar URL resultados (Enlace a tablas en los href de etiquetas a cuyo texto es 'Results')
def encontrar_enlace_resultados (driver):
    enlace_resultados=driver.find_elements(By.TAG_NAME, 'a') #De entre todos los a
    for elemento in enlace_resultados:
        if elemento.text=='Results': #El de texto='Results'
            return (elemento.get_attribute('href')) #Pedir el html de su href


#Función: extrae el resultado de una competición/enlace en formato: [[Cabeceras],[fila1], [fila2]...,[fila n]]
def extraer_informacion(driver):
    try:
        resultado=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: buscar_info_tabulada(driver))
        print(f'Se ha creado la lista con los resultados de la competición: {driver.current_url}')

        #Arreglamos el formato:
        sobrante=resultado[0].pop()

        #Añadir cabeceras/atributos
        resultado[0].append('SP points')
        resultado[0].append('FS points')

        #Quitar el str vacío de cada deportista  en la posición 6
        for i in range (1, len(resultado)): 
            if '' in resultado[i]:
                resultado[i].remove('')

        #Devolver resultado
        return resultado
    except TimeoutException: #Si la competición no tiene resultados publicados
        print(f'Los resultados de la competición no están disponibles: {driver.current_url}')
        return []



#Función: escoger segunda opción de categoría en desplegable, es decir, la que no aparece de forma predeterminada al abrir enlace (para cada tipo de competición)
def escoger_2_categoria(driver):

    #Encontrar desplegable opciones
    opciones=driver.find_elements(By.TAG_NAME, 'button')
    for elemento in opciones:
        for hijo in elemento.find_elements(By.TAG_NAME, 'span'):

            #Actuar según opción
            if hijo.get_attribute('textContent')=='Men': #Tipo 1
                #Abrir desplegable
                elemento.click()

                #Encontrar y clicar categoría
                categoria=driver.find_elements(By.TAG_NAME, 'button')
                for el in categoria:
                    if el.get_attribute('textContent')=='Women':
                        el.click()
                        return 1

            elif hijo.get_attribute('textContent')=='Junior Men': #Tipo 2
                #Abrir desplegable
                elemento.click()

                #Encontrar y clicar categoría
                categoria=driver.find_elements(By.TAG_NAME, 'button')
                for el in categoria:
                    if el.get_attribute('textContent')=='Junior Women':
                        el.click()
                        return 1

    return None #Si no se ha podido realizar la operación


# In[10]:


def guardar_resultados(informacion_competiciones):
    #Guardamos los resultados en CSV y JSON

    with open('competiciones_25_26.csv', 'w', newline='', encoding='utf-8-sig') as fichero:

        escritor=csv.writer(fichero, delimiter=';')

        #Cabeceras/atributos de la tabla CSV
        escritor.writerow(['Competicion', 'Categoria','RK', 'NAME', 'NATION', 'POINTS','SP', 'FS', 'SP points', 'FS points'])

        #Recorrido de las competiciones
        for url, competicion in informacion_competiciones.items():

            #Recorrer las categorías de cada competición
            for categoria, tabla in competicion.items():
                if categoria!='Type':

                    #Recorrer los deportistas, omitiendo la cabecera (primer elemento de la lista)
                    for fila in tabla:
                        escritor.writerow([url, categoria]+fila)

    print(f'Resultados guardados en competiciones_25_26.csv')


    with open('competiciones_25_26.json', 'w', encoding='utf-8') as fichero:
        json.dump(informacion_competiciones, fichero, ensure_ascii=False, indent=4)

    print(f'Resultados guardados en competiciones_25_26.json')


# In[1]:


#Competiciones:
def filtrado_competiciones(datos):
    '''
    Elimina a las personas que no compitieron
    Unifica el símbolo de los valores faltantes
    '''

    copia=datos
    datos={}
   #Llegar a iterar cada fila de resultados
    for url, datos_competi in copia.items(): 
            datos[url]={'Type':copia[url]['Type']} #Añadir competición (Sin resultados, solo el tipo)

            #Para explorar los resultados de cada categoría
            for k, v in datos_competi.items(): 
                if k!='Type':
                    datos[url][k]=[] #Añadir categoría (resultados vacíos)
                    if v!=[]: #Añadir cabeceras
                        datos[url][k].append(v[0])

                    #Recorrer cada fila de resultados (excepto la primera, que tiene cabeceras)
                    for fila in v[1:]: 
                        #CORRECCIÓN 1: ELIMINAR LAS FILAS DONDE LOS DEPORTISTAS TENGAN - O 0 RANK O POINTS
                        if fila[0] not in {'0.00','-'} and fila[3] not in {'0.00', '-'}:
                            #CORRECCIÓN 2: SI NO TIENE PUNTOS NI RANKING EN SP O FS, ESCRIBIR VALOR NONE:
                                #Para SP
                                if fila[4] in {'0.00','-'} or fila[6]  in {'0.00', '-'}:
                                    fila[4]=None
                                    fila[6]=None

                                #Para FS
                                if fila[5] in {'0.00','-'} or fila[7]  in {'0.00', '-'}:
                                    fila[5]=None
                                    fila[7]=None

                                #Añadir fila a diccionario
                                datos[url][k].append(fila)

    return datos


# In[ ]:




