#!/usr/bin/env python
# coding: utf-8

# In[ ]:


#IMPORTS
from Programa_principal_ranking_internacional_ISU import pedir_parametros_ranking_ISU
from Programa_principal_competiciones_ISU import pedir_parametros_competiciones_ISU
from Programa_principal_deportistas_ISU import pedir_parametros_deportistas_ISU

# In[1]:


def funcion_general_parametros_ISU():
    #Escoger materia
    materia=-1
    while materia not in {'0', '1', '2'}:
        if materia!=-1:
            print(f'El valor introducido no es válido. Introduzca otro')
        materia=input(f'Escoge la materia a explorar: \nRankings internacionales: 0 \nCompeticiones: 1 \nFichas deportivas de patinadores: 2\n')

    #Para rankings
    if materia=='0':
        params=pedir_parametros_ranking_ISU()

    #Para competiciones
    elif materia=='1':
        params=pedir_parametros_competiciones_ISU()
    #Para fichas deportivas
    else:
        params=pedir_parametros_deportistas_ISU()

    #Juntar todo en una lista
    d_conversion={'0': 'Rankings', '1': 'Competiciones', '2': 'Deportistas'}
    peticion=[d_conversion[materia]]+params

    #Devolver lista
    return peticion

