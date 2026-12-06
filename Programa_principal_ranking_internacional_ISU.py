#!/usr/bin/env python
# coding: utf-8

# # DESCARGA DE LOS ISU WOLRD STANDINGS WOMEN Y MEN OVERALL (Para junior y adultos)

# ### Pasos a seguir: (Primero para la categoría men y luego para women)
# 0. Crear conexión y aceptar cookies
# 1. Buscar etiqueta h3 con texto 'ISU World Standings Women/Men Overall' y clicar. (Si no interactua, coger etiqueta a que tenga de hijo h3 y guardar su href (el h3 con el texto está dentro de una etiqueta a que tiene de href el enlace para entrar al ranking)
# 2. Darle a View More hasta el final
# 3. Cada elemento h2 es una fila. Quedarme con su txt
# 3.1. Meter todos los .text en una lista
# 4. Juntar las dos categorías en una misma lista
# 5. Guardar los valores de las variables en un archivo. (En csv y en json)

# In[7]:


#Librerías
import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from pprint import pprint
import csv
import time


# # Funciones de scrapping

# ## PARA HOMBRES

# In[15]:


def ranking_hombres_ISU():

    #Crear conexión driver
    driver=webdriver.Chrome()
    driver.get('https://isu-skating.com/en/figure-skating/world-standings/?type=WS&season=1')
    print("Objeto driver creado")

    #INTRERACIÓN BOTÓN: aceptar cookies
    time.sleep(1) #Para dar tiempo a que aparezca botón
    boton_aceptar=driver.find_element(By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll")
    boton_aceptar.click()
    print("Cookies aceptadas")

    '''
    ##############
          1        Seleccionar tabla 'ISU World Standings Men Overall' 
    ##############
    ''' 
    print(f'Comenzamos con los hombres')

    #Buscar tabla
    enlace_tabla_m=driver.find_elements(By.TAG_NAME, 'a') #Etiqueta a

    #Elegir la correcta de todas las coicidencias
    for elemento in enlace_tabla_m:
        for descendiente_h3 in elemento.find_elements(By.TAG_NAME, 'h3'): #Tiene un descendiente h3 
            if descendiente_h3.text=='ISU World Standings Men Overall': #Cuyo texto es 'ISU World Standings Men Overall'
                enlace_tabla_m=elemento.get_attribute('href')
                break

    print(f'Tabla \'ISU World Standings Men Overall\' encontrada. Href = {enlace_tabla_m}')

    #Abrir href (se encuentra en una etiqueta 'a' dentro de tabla_m)
    driver.get(enlace_tabla_m) 
    print(f'Tabla \'ISU World Standings Men Overall\' abierta')


    '''
    ##############
          2           Clicar 'View More' hasta alcanzar todos los deportistas
    ############## 
    '''


    #Buscar el botón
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

    print('Hemos alcanzado todos los deportistas. Procedemos a guardar las URIs de cada uno')

    '''
    ##############
          3           Extraer resultados
    ############## 
    '''
    #Encontrar info de una fila
    deportista_m=driver.find_elements(By.TAG_NAME, 'h2')
    print(f'Hemos obtenido el código todas las filas/deportista')

    #Sacamos campos de información
    info_todos_deportistas_m=[]
    print(f'Comenzamos a extraer los campos de información de cada deportista')

    #Cada deportista
    for deportista_m in deportista_m: 
        info_cada_deportista_m=[]

        #Cada etiqueta div (campos de info de etiqueta div (ranking y puntos)
        for etiqueta in deportista_m.find_elements(By.TAG_NAME, 'div'): 
            if etiqueta.text.isdigit():
                info_cada_deportista_m.append(etiqueta.text)


        #Cada etiqueta span de ese deportista (campos de info de etiqueta span)
        for etiqueta in deportista_m.find_elements(By.TAG_NAME, 'span'): 
            '''
            En primer lugar aparece el nombre completo, en segundo lugar solamente el apellido y en tercer lugar el país. Por ejemplo:
            Iteración 1: 'Ilia MALININ'
            Iteración 2: 'MALININ'
            Iteración 3: 'USA'
            (No añadiremos el apellido suelto)

            No usamos un '.text' porque la etiqueta span para el país usa la clase md:hidden, por lo que no se puede ver con .text
            '''
            #Para no añadir el apellido suelto
            if etiqueta.text!='SIGN UP FOR ISU NEWSLETTERS':
                if info_cada_deportista_m[-1].isdigit() or etiqueta.get_attribute('textContent') not in info_cada_deportista_m[-1]: #El apellido es parte del nombre completo, añadido justo antes. Añado el isdigit porque en la primera ejecución se intenta comparar 'Ilia MALININ' que es str con su rank, que es un número (pero guardado en str), por lo tanto da error. Es por ello, que si el último elemento (y primero) es int, no se debe realizar la comparación. Además, la última etiqueta h2 tiene de texto 'Sign up for ISU newsletters' en lugar de referirse a un deportista
                    info_cada_deportista_m.append(etiqueta.get_attribute('textContent'))

        #Añadir campos del deportista a la lista global
        if info_cada_deportista_m!=[]:
            #Si falta el país, añadir None
            if len(info_cada_deportista_m)==3:
                info_cada_deportista_m.append(None)
            info_todos_deportistas_m.append(info_cada_deportista_m)

    driver.quit()

    print(f'La extracción de datos de hombres ha finalizado')
    return info_todos_deportistas_m


# ## PARA MUJERES

# In[13]:


def ranking_mujeres_ISU():
    #Crear conexión driver
    driver=webdriver.Chrome()
    driver.get('https://isu-skating.com/en/figure-skating/world-standings/?type=WS&season=1')
    print("Objeto driver creado")

    #INTRERACIÓN BOTÓN: aceptar cookies
    import time
    time.sleep(1) #Para dar tiempo a que aparezca botón
    boton_aceptar=driver.find_element(By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll")
    boton_aceptar.click()
    print("Cookies aceptadas")

    '''
    ##############
          1        Seleccionar tabla 'ISU World Standings Women Overall' 
    ##############
    ''' 
    print(f'Seguimos con las mujeres')

    #Buscar tabla
    enlace_tabla_w=driver.find_elements(By.TAG_NAME, 'a') #Etiqueta a

    #Elegir la correcta de todas las coicidencias
    for elemento in enlace_tabla_w:
        for descendiente_h3 in elemento.find_elements(By.TAG_NAME, 'h3'): #Tiene un descendiente h3 
            if descendiente_h3.text=='ISU World Standings Women Overall': #Cuyo texto es 'ISU World Standings Men Overall'
                enlace_tabla_w=elemento.get_attribute('href')
                break

    print(f'Tabla \'ISU World Standings Women Overall\' encontrada. Href = {enlace_tabla_w}')

    #Abrir href (se encuentra en una etiqueta 'a' dentro de tabla_m)
    driver.get(enlace_tabla_w) 
    print(f'Tabla \'ISU World Standings Women Overall\ abierta')


    '''
    ##############
          2           Clicar 'View More' hasta alcanzar todos los deportistas
    ############## 
    '''


    #Buscar el botón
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

    print('Hemos alcanzado todos los deportistas. Procedemos a guardar las URIs de cada uno')

    '''
    ##############
          3           Extraer los rankings
    ############## 
    '''
    #Encontrar info de una fila
    deportista_w=driver.find_elements(By.TAG_NAME, 'h2')
    print(f'Hemos obtenido el código todas las filas/deportista')

    #Sacamos campos de información
    info_todos_deportistas_w=[]
    print(f'Comenzamos a extraer los campos de información de cada deportista')

    #Cada deportista
    for deportista_w in deportista_w: 
        info_cada_deportista_w=[]

        #Cada etiqueta div (campos de info de etiqueta div (ranking y puntos)
        for etiqueta in deportista_w.find_elements(By.TAG_NAME, 'div'): 
            if etiqueta.text.isdigit():
                info_cada_deportista_w.append(etiqueta.text)


        #Cada etiqueta span de ese deportista (campos de info de etiqueta span)
        for etiqueta in deportista_w.find_elements(By.TAG_NAME, 'span'): 
            '''
            En primer lugar aparece el nombre completo, en segundo lugar solamente el apellido y en tercer lugar el país. Por ejemplo:
            Iteración 1: 'Ilia MALININ'
            Iteración 2: 'MALININ'
            Iteración 3: 'USA'
            (No añadiremos el apellido suelto)

            No usamos un '.text' porque la etiqueta span para el país usa la clase md:hidden, por lo que no se puede ver con .text
            '''
            #Para no añadir el apellido suelto
            if etiqueta.text!='SIGN UP FOR ISU NEWSLETTERS':
                if info_cada_deportista_w[-1].isdigit() or etiqueta.get_attribute('textContent') not in info_cada_deportista_w[-1]: #El apellido es parte del nombre completo, añadido justo antes. Añado el isinstance porque en la primera ejecución se intenta comparar 'Ilia MALININ' que es str con su rank, que es un número (aunque sea un str), por lo tanto da error. Es por ello, que si el último elemento (y primero) es int, no se debe realizar la comparación. Además, la última etiqueta h2 tiene de texto 'Sign up for ISU newsletters' en lugar de referirse a un deportista
                    info_cada_deportista_w.append(etiqueta.get_attribute('textContent'))

        #Añadir campos del deportista a la lista global
        if info_cada_deportista_w!=[]:
            #Si falta el país, añadir None
            if len(info_cada_deportista_w)==3:
                info_cada_deportista_w.append(None)
            info_todos_deportistas_w.append(info_cada_deportista_w)

    driver.quit()

    print(f'La extracción de datos de mujeres ha finalizado')
    return info_todos_deportistas_w


# # Función de extracción con filtrado

# In[27]:


def extraer_con_filtros_ranking_ISU (filtros):
    '''
     Ranking (CSV): - Categoría: Men Overall, Women Overall 
                    - País: seleccionar filas solo de x país
                    - Rank: nº máx. (si hay empate, coger ambos)

    Recibe: filtros=[Categoría={None,'Men Overall','Women Overall'}, País={None,'Cod_país'}, Rank={None, 'Número'}]

    Devuelve: los datos extraídos según los parámetros (En string CSV)
    '''
    #Separar en variables por claridad
    categoria=filtros[0]
    pais=filtros[1]
    rank=filtros[2]

    #Categorías
    if categoria==None:
        #Crear csv con ambos
        info_todos_deportistas_w=ranking_mujeres_ISU()
        info_todos_deportistas_m=ranking_hombres_ISU()

        #Añadir columna categoría
        for fila in info_todos_deportistas_m:
            fila.insert(3, 'Men Overall')

        for fila in info_todos_deportistas_w:
            fila.insert(3, 'Women Overall')

        datos=info_todos_deportistas_m+info_todos_deportistas_w

    elif categoria=='Men Overall':
        #Crear archivo hombres
        datos=ranking_hombres_ISU()

        #Añadir columna categoría
        for fila in datos:
            fila.insert(3, 'Men Overall')

    else:
        #Crear archivo mujeres
        datos=ranking_mujeres_ISU()

        #Añadir columna categoría
        for fila in datos:
            fila.insert(3, 'Women Overall')

    #País
    if pais!=None:
        #Coger filas con el código_país
        copia=datos
        datos=[]
        for i in range(len(copia)): #Datos es una lista tal que [rank, puntos, Nombre, categoria, cod_país]
            if copia[i][-1]==pais: #Si la fila contiene el país, añadirla
                datos.append(copia[i])             
        print(f'Deportistas después de filtrar por país:', len(datos))

    #Ranking
    if rank!=None:
        #Coger filas con el código de ranking menor a ese
        copia=datos
        datos=[]
        for i in range(len(copia)): #Datos es una lista tal que [rank, puntos, Nombre, categoría, cod_país]
            if int(copia[i][0])<=rank: #Si el número de ranking es menor o igual al límite, añadir
                datos.append(copia[i])

        print(f'Deportistas después de filtrar por ranking:', len(datos))

    #Convertir datos a CSV
    with open('ranking_ISU_filtrado.csv', 'w', newline='', encoding='utf-8-sig') as archivo: #csv
        escritor=csv.writer(archivo, delimiter=";")
        #Atributos
        escritor.writerow(['Ranking', 'Puntos', 'Nombre', 'Categoría', 'País'])
        #Datos de los deportistas
        escritor.writerows(datos)

    #Crear variable con contenido del CSV
    with open('ranking_ISU_filtrado.csv', 'r', encoding='utf-8-sig') as archivo:
        contenido_csv = archivo.read()

    #Devolver datos
    return contenido_csv


# # Función de filtrado

# In[3]:


def pedir_parametros_ranking_ISU():
    '''
    A través de inputs (donde en vez de devolver la palabra completa, por simplicidad se devuelve un número) consigue los filtros
    Convierte los inputs en la palabra correcta
    Los añade a una lista

    Devuelve: filtros=[Categoría={None,'Men Overall','Women Overall'}, País={None,'Cod_país'}, Rank={None, 'Número'}]

    '''

    print(f'Vamos a escoger los filtros de la extracción. Si no se quiere escoger ese filtro, devolver \'None\'')

    #CATEGORÍA:
    #Escoger opción (según número)
    cat=-1
    while cat not in {'0', '1', 'None'}:

        if cat!=-1: #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        cat=str(input(f"Escoger categoría de la cual se quieren extraer los rankings: \n"
                     f"Men Overall: escribir 0 \n"
                     f"Women Overall: escribir 1 \n"
                     f"No filtrar: escribir None"))    

    print('Se ha escogido', cat)

    #Dar valor original
    if cat=='0':
        cat='Men Overall'
    elif cat=='1':
        cat='Women Overall'
    else:
        cat=None

    #PAÍS:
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

    #RANK:
    #Identificador
    rank=''
    while not (rank.isdigit() or rank=='None'):

        if rank!='': #Ejecutar todas las iteraciones excepto la primera
            print('El valor no es válido. Escoge otro')

        rank=(input(f"Escoger subconjunto de los n mejores rankings: \n"
                     f"Escribir el límite superior (Por ejemplo: 3 para extraer los mejores 3 rankings)"
                     f"No filtrar: escribir None"))    

    print('Se ha escogido', rank)

    #Dar valor original
    if rank=='None':
        rank=None
    else:
        rank=int(rank)


    #AÑADIR A LISTA:
    return [cat, pais, rank]


# In[ ]:




