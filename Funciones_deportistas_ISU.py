#!/usr/bin/env python
# coding: utf-8

# In[ ]:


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


# ### Funciones Parte 1

# In[4]:


'''
##############
      1        Acceder a la lista de deportistas hombres/mujeres (desplegables)
##############
''' 
#Función: establecer el filtro de la categoría (para poder acceder a la lista que buscamos en la URL)
def establecer_filtros(driver, categoria):

    #Función: encontrar desplegable categorías (buscamos botón donde texto ='All')
    def encontrar_boton_all(driver):
        boton=driver.find_elements(By.TAG_NAME, 'button') #Etiqueta button
        for elemento in boton:
            if elemento.text=='All': #Texto 'All'
                boton=elemento
                return boton
        return None

    #Función: Encontrar botón categoría en desplegable
    def encontrar_boton_categoria (driver, categoria):
        boton_categoria=driver.find_elements(By.TAG_NAME, 'li') #Etiqueta li
        for elemento in boton_categoria:
            if elemento.text==categoria: 
                boton_categoria=elemento
                return boton_categoria
        return None

    #Localizar botón all
    try:
        boton_all=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: encontrar_boton_all(driver))
    except TimeoutException:
        raise TimeoutException (f'No se ha encontrado el desplegable \'All\', por lo que no se puede encontrar la tabla de deportistas con la que queremos trabajar')

    #Abrir desplegable
    boton_all.click()
    print(f'Desplegable categoría {categoria} abierto')

    #Localizar botón categoría
    try:
        boton_categoria=WebDriverWait(driver, timeout=10, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: encontrar_boton_categoria(driver, categoria))
    except TimeoutException:
        raise TimeoutException (f'No se ha encontrado la opción \'{categoria}\' en el desplegable, por lo que no se puede encontrar la tabla de deportistas con la que queremos trabajar')

    #Marcar/clicar la categoría
    boton_categoria.click()
    print(f'Opción {categoria} clicada en el desplegable')


# In[5]:


'''
##############
      2           Clicar 'View More' hasta alcanzar todos los deportistas
############## 
'''

#Función: clicar View More mientras exista hasta tener acceso visible a todos los deportistas
def cargar_todos_deportistas(driver):
    #Función: buscar botón 'View More'
    def encontrar_boton():
        boton_view_more=None
        botones=driver.find_elements(By.TAG_NAME, 'button') #botones

        for elemento in botones: #Que tengan un hijo <span> con data-hover='View more'
            for hijo in elemento.find_elements(By.TAG_NAME, 'span'): 
                if hijo.get_attribute('data-hover')=='View More':
                    boton_view_more=elemento
        return boton_view_more    

    #Encontrar botón View More inicialmente
    boton_view_more=encontrar_boton()
    print(f'Botón View More encontrado')

    #Pulsar el botón hasta que no aparezca
    contador=0 #OPCIONAL. Para mostrar en print
    while boton_view_more is not None:
        abrir_boton_view_more=ActionChains(driver)
        abrir_boton_view_more.move_to_element(boton_view_more)
        abrir_boton_view_more.click()
        abrir_boton_view_more.perform()
        time.sleep(1)
        contador+=1
        print(f'Pulso botón "View More" {contador}')
        boton_view_more=encontrar_boton()

        #Si no encontramos el botón, últimas comprobaciones para asegurarnos de que no quedan más deportistas
        if boton_view_more is None:
            print('No se encuentra el botón. Lo volvemos a buscar')
            for i in range (3):
                time.sleep(3)
                boton_view_more=encontrar_boton()
                if boton_view_more is not None: #Si se encuentra, no esperar los 9 segundos
                    break


# In[6]:


'''
##############
      3                        Obtener enlaces de atributo href de cada deportista
##############
'''
def obtener_uris_deportistas(driver):
    #Encontrar elementos de filas de cada deportista
    enlaces=driver.find_elements(By.TAG_NAME, 'a') #Etiqueta <a>

    #Guardar sus uris
    uris=[]

    #Coger 'href' válidos
    for enlace in enlaces:
        href=enlace.get_attribute('href')
        if href is not None and re.match(r'https://isu-skating\.com/en/figure-skating/skaters/\w', href) is not None: #Uso de expresiones regulares (estudiado en EDA)
            if href not in uris:
                uris.append(href)

    #Devolver resultado
    return uris


# # Funciones parte 2

# In[7]:


'''
##############
      4                        Guardar datos de cada enlace
##############
'''

#Estando el driver en una URI correspondiente a un patinador, devuelve diccionario con sus datos
def extraer_datos_deportista(driver):

    #FUNCIONES BÚSQUEDA DE CAMPOS DE INFORMACIÓN (de cada página de deportista)
    def buscar_nombre(driver): # 'Nombre APELLIDOS'
        return driver.find_element(By.TAG_NAME, 'h3').text


    def buscar_cancion(driver): # ['Music Short Program as of season 2026/2027\nMatrix by Johnny Klimek, Tom Tykwer', 'Music Free Skating / Free Dance as of season 2026/2027\nMy Way by Frank Sinatra']
        cancion=driver.find_elements(By.CLASS_NAME, 'title-content-box')
        return [i.text for i in cancion]


    def buscar_info_no_tabulada(driver): #Ejemplo:['Men', 'KAZ', 'Date of birth', '19.08.2007', 'Height', 'N/A', 'Place of birth', 'N/A', 'Hobbies', 'N/A']
        info_no_tabulada=[texto.text for texto in driver.find_elements(By.TAG_NAME, 'span') if texto.text.strip() not in ('', 'EN', 'FIGURE SKATING', 'Consent Selection')] #Ponemos if texto.text.strip()!='' porque aparecían etiquetas sin texto también
        return info_no_tabulada


    def buscar_bio (driver):
        div=driver.find_elements(By.TAG_NAME, 'div')
        for elemento in div:
            if 'bio-left' in elemento.get_attribute('class').split():
                bio=elemento.find_element(By.TAG_NAME, 'p')
                return [bio.text]
        return []


    def buscar_info_tabulada(driver):
        info_tablas_html=driver.find_elements(By.TAG_NAME, 'table')
        info_tablas=[] #Contiene una lista por cada tabla que hay

        #Sacar texto del html
        for i, tabla in enumerate(info_tablas_html):
            contenido_tabla=[] #Contiene info de una tabla

            for fila in tabla.find_elements(By.TAG_NAME, 'tr'):
                l_fila=[] #Contiene info de una fila de una tabla

                for atributo in fila.find_elements(By.TAG_NAME, 'th'):
                    l_fila.append(atributo.text) 
                for dato in fila.find_elements(By.TAG_NAME, 'td'):
                    l_fila.append(dato.text)

                contenido_tabla.append(l_fila) #Añadir fila a info de tablas
            info_tablas.append(contenido_tabla) #Añadir tabla a info todas las tablas

        return info_tablas
    #FIN DE FUNCIONES DE CAMPO DE INFORMACIÓN


    #Esperar hasta que se cargue el nombre del deportista para comenzar
    try:
        WebDriverWait(driver, timeout=15, ignored_exceptions=(StaleElementReferenceException,)).until(lambda d: d.find_element(By.TAG_NAME, 'h3'))

    except TimeoutException:
        raise TimeoutException(f'No se ha cargado el perfil del deportista')

    #Crear variable con campos de información
    try:
        info_cada_deportista={'Name': buscar_nombre(driver),
                              'Music choices': buscar_cancion(driver),
                              'General info': buscar_info_no_tabulada(driver),
                              'Biography': buscar_bio(driver),
                              'Results': buscar_info_tabulada(driver)} #Mantenemos el formato en inglés porque los campos de información están en inglés

    #Si da el error (ocurre en un 15% de los casos aproximadamente), volver a intentarlo
    except StaleElementReferenceException:
        info_cada_deportista={'Name': buscar_nombre(driver),
                              'Music choices': buscar_cancion(driver),
                              'General info': buscar_info_no_tabulada(driver),
                              'Biography': buscar_bio(driver),
                              'Results': buscar_info_tabulada(driver)} #Mantenemos el formato en inglés porque los campos de información están en inglés

    #Devolver resultado
    return info_cada_deportista
'''
La estructura queda:
{'Name': 'Nombre APELLIDOS',
 'Music choices': [Canción SP, Canción FS],
 'General info': ['EN', 'Men', 'KAZ', 'Date of birth', '19.08.2007', 'Height', 'N/A', 'Place of birth', 'N/A', 'Hobbies', 'N/A'] por ejemplo,
 'Biography': [\'Biografía\'],
 'Results': [Tablas]}
(Puede haber listas vacías)
'''


# In[8]:


'''
##############
      5                       Recuperar información de otras ejecuciones
##############
'''

#Función: recuperar resultados parciales de otras ejecuciones (de la información de cada deportista)
def recuperar_anterior():
    try:
        #Extraer datos fichero
        with open('datos_deportistas_parcial.json', 'r', encoding='utf-8') as fichero:
            info_todos_deportistas=json.load(fichero)

        #Asegurar que existen las dos categorías (que el formato del fichero es correcto)
        for categoria in categorias:
            if categoria not in info_todos_deportistas:
                raise ValueError(f'El archivo parcial tiene un formato incorrecto. Debe arreglarse antes de comenzar con el programa')

        print(f'Resultados parciales anteriores recuperados')

    except FileNotFoundError:
        info_todos_deportistas={'Men': {},'Women': {}}

    return info_todos_deportistas

