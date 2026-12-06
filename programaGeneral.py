# Progama general scraping World Athletics

from funcionesCompetitions import inicializar_competitions, param_competitions
from funcionesAtletas import inicializar_atletas, param_atletas
from funcionesRecords import inicializar_records, param_records

def inicializar_general():
    print("-"*42)
    print("Programa general: scraping World Athletics")
    print("-"*42)
    print("""Objetos disponibles:
    --> Competiciones: las competiciones de atletismo para una ventana de tiempo determinada.
    --> Atletas: lista de atletas con su mejor marca en varias disciplinas.
    --> Records: muestra los records mundiales, continentales, sub-20 y demás para distintas disciplinas.\n""")
    res = ""
    obj = input("Elige un objeto (Competiciones / Atletas / Records): ").lower()
    if obj == "competiciones":
        res = inicializar_competitions()
    elif obj == "atletas":
        res = inicializar_atletas()
    elif obj == "records":
        res = inicializar_records()
    else:
        raise Exception("Error: elegir un objeto entre los tres especificados.")
    return res

if __name__ == "__main__":
    inicializar_general()


# Función alternativa de parámetros para el socket (solo elegir objetos):
def param_objetos():
    print("-"*18)
    print("Scraping Atletismo")
    print("-"*18)
    print("""Objetos disponibles:
    --> Competiciones: las competiciones de atletismo para una ventana de tiempo determinada.
    --> Atletas: lista de atletas con su mejor marca en varias disciplinas.
    --> Records: muestra los records mundiales, continentales, sub-20 y demás para distintas disciplinas.\n""")
    obj = input("Elige un objeto (Competiciones / Atletas / Records): ").lower()
    if obj == "competiciones":
        params = param_competitions()
        return (obj,) + params
    elif obj == "atletas":
        params = param_atletas()
        return (obj,) + params
    elif obj == "records":
        eventid = param_records()
        return (obj, str(eventid))
    else:
        raise ValueError("Error: elegir un objeto de los especificados.")

