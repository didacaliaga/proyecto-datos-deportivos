# Visualización de datos deportivos

Proyecto de la asignatura **Adquisición y Transmisión de Datos (ATD)** del Grado en Ciencia de Datos (Universitat Politècnica de València).

<!-- Resume en 2-3 frases qué hace el proyecto en conjunto: scraping de federaciones deportivas internacionales (World Athletics, ISU, FEI) y transmisión de datos mediante un servidor y varios clientes TCP. Ajusta el texto a vuestro enfoque. -->

## Índice

1. [Estructura del repositorio](#estructura-del-repositorio)
2. [Requisitos y librerías](#requisitos-y-librerías)
3. [Preparación](#preparación)
4. [Uso](#uso)
5. [Módulos de scraping](#módulos-de-scraping)
6. [Servidor y clientes TCP](#servidor-y-clientes-tcp)
7. [Notas y limitaciones](#notas-y-limitaciones)
8. [Autoría](#autoría)

---

## Estructura del repositorio

```
proyecto/
├── README.md
├── requirements.txt
├── .gitignore
├── clienteSOLICITAR.py           # cliente para el servidor
├── servidorGeneral.py            # servidor
├── programaGeneral.py            # programa general de WA
├── configRecords_ejemplo.py      # plantilla de configuración de WA (sin la clave real)
├── funcionesCompetitions.py      # World Athletics: competiciones
├── funcionesAtletas.py           # World Athletics: atletas
├── funcionesRecords.py           # World Athletics: récords
├── fei_parametros.py             # FEI parámetros
├── filtrar_fei.py                # FEI filtrado de datos
├── filtrado.py                   # RFHE limpieza noticias
├── noticias_rfhe.py              # RFHE parsing noticias
├── resultados_rfhe.py            # RFHE parsing resultados
├── Funcion_general_parametros_ISU.py
├── Funciones_competiciones_ISU.py
├── Funciones_deportistas_ISU.py
├── Programa_principal_competiciones_ISU.py
├── Programa_principal_deportistas_ISU.py
├── Programa_principal_ranking_internacional_ISU.py
├── wikipedia.py                  # Wikipedia parsing y funciones para medalleros
```

## Requisitos y librerías

- Versión de Python: 3.11
- Librerías necesarias:
   - socket
   - pandas
   - struct
   - io
   - csv
   - selenium
   - pprint
   - re
   - time
   - json
   - os
   - datetime
   - requests
   - bs4
   - urllib
   - difflib
- Llave API (hay un ejemplo e instrucciones en el archivo configRecords_ejemplo.py).

## Preparación

1. Clona el repositorio:
   ```
   git clone https://github.com/USUARIO/REPOSITORIO.git
   cd REPOSITORIO
   ```
2. Instala las dependencias:
   ```
   pip install -r requirements.txt
   ```
3. Si se requiere visualizar datos para los records de atletismo, lea las instrucciones de configRecords_ejemplo.py
   ```
   # Archivo configRecords_ejemplo.py

   """
   Para acceder al payload de la respuesta en la web (el fichero en formato json que contiene la tabla) se requiere de una cabecera llamada x-api-key. Esta no puede compartise para ejecutar los archivos en dispositivos distintos, por tanto se tendrá que obtener con DevTools o otros métodos en Python."""

   LLAVE_API = "su-llave-api"
   ```

## Uso

### Programa general: servidor y cliente

```
python servidorGeneral.py
python clienteSOLICITAR.py             # en otra terminal
```

El programa permite elegir de qué disciplina se quiere obtener datos, y posteriormente los objetos que se quiere visualizar.

## Notas y limitaciones

- La API de World Athletics que se usa para los récords no está documentada oficialmente y necesita una clave en las cabeceras; si la web la cambia, hay que actualizarla.
- Mantén un ritmo moderado de peticiones para no sobrecargar las webs.
- No hay medalleros para algunas combinaciones de parámetros específicas.
- Especificar demasiado los parámetros para algunos objetos en los diversos deportes podría devolver dataframes vacíos. Si esto pasa, revísense los parámetros.
- Algunos parámetros no tienen forma de revisar si son correctos para el scraping en la web (como los códigos de tres letras de los países), para ello se ofrecerá alguna instrucción en la consola.

## Autoría

- Dídac Aliaga Codina, María Gómez Parra, Ikhlas Mansouri Mamjoud, Teresa Martínez Díaz
- Asignatura: Adquisición y Transmisión de Datos (ATD), UPV
- Curso 2026/2027
