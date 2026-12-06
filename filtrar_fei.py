import os
import pandas as pd

MAPA_DISCIPLINA_CSV = {
    "salto": "jumping",
    "doma": "dressage",
    "concurso": "eventing",
}


def _localizar_csv_ranking(disciplina_es: str, anio: str) -> str:
    sufijo = MAPA_DISCIPLINA_CSV[disciplina_es]
    nombre = f"ranking_fei_{sufijo}_{anio}.csv"
    if os.path.exists(nombre):
        return nombre
    ruta_data = os.path.join("data", nombre)
    return ruta_data if os.path.exists(ruta_data) else nombre


def _localizar_csv_jjoo(vista: str) -> str:
    nombre = "juegos2024_por_juez.csv" if vista == "por_juez" else "juegos2024_punt_media.csv"
    ruta = os.path.join("juegos_olímpicos_fei", nombre)
    return ruta if os.path.exists(ruta) else nombre


def _obtener_ranking(
    disciplina: str,
    anio: str = "2026",
    pais: str = "NONE",
    max_pos: str = "NONE",
    min_pts: str = "NONE",
    caballo: str = "NONE",
) -> str:
    anio_val = anio if anio != "NONE" else "2026"
    ruta_csv = _localizar_csv_ranking(disciplina, anio_val)
    if not os.path.exists(ruta_csv):
        return f"Error;No se encontró el archivo {ruta_csv}\n"

    res = pd.read_csv(ruta_csv, sep=";", encoding="utf-8-sig")

    if pais != "NONE" and "Pais_NF" in res.columns:
        res = res[res["Pais_NF"].astype(str).str.strip().str.upper() == pais.upper()]

    if max_pos != "NONE" and max_pos.isdigit() and "Posicion" in res.columns:
        res = res[pd.to_numeric(res["Posicion"], errors="coerce") <= int(max_pos)]

    if min_pts != "NONE" and "Puntos" in res.columns:
        pts_num = pd.to_numeric(
            res["Puntos"].astype(str).str.replace(",", "", regex=False),
            errors="coerce",
        )
        res = res[pts_num >= float(min_pts.replace(",", "."))]

    if caballo != "NONE" and "Caballo" in res.columns:
        res = res[res["Caballo"].astype(str).str.contains(caballo, case=False, na=False)]

    if res.empty:
        return "Aviso;No hay filas que cumplan los filtros solicitados\n"
    return res.to_csv(sep=";", index=False)


def get_ranking_salto(anio="2026", pais="NONE", max_pos="NONE", min_pts="NONE", caballo="NONE") -> str:
    return _obtener_ranking("salto", anio, pais, max_pos, min_pts, caballo)


def get_ranking_doma(anio="2026", pais="NONE", max_pos="NONE", min_pts="NONE", caballo="NONE") -> str:
    return _obtener_ranking("doma", anio, pais, max_pos, min_pts, caballo)


def get_ranking_concurso(anio="2026", pais="NONE", max_pos="NONE", min_pts="NONE", caballo="NONE") -> str:
    return _obtener_ranking("concurso", anio, pais, max_pos, min_pts, caballo)


def get_jjoo(vista="media", pais="NONE", max_pos="NONE", min_pts="NONE", extra="NONE") -> str:
    vista_val = vista.lower() if vista != "NONE" else "media"
    ruta_jjoo = _localizar_csv_jjoo(vista_val)

    if not os.path.exists(ruta_jjoo):
        try:
            from scraping_jjoo import scrapear_jjoo
            scrapear_jjoo()
        except Exception as e:
            return f"Error;No existe {ruta_jjoo} y no se pudo ejecutar el scraping: {e}\n"

    if not os.path.exists(ruta_jjoo):
        return f"Error;No se encontró el archivo {ruta_jjoo}\n"

    res = pd.read_csv(ruta_jjoo, sep=";", encoding="utf-8-sig")

    if pais != "NONE" and "Pais" in res.columns:
        res = res[res["Pais"].astype(str).str.strip().str.upper() == pais.upper()]

    if max_pos != "NONE" and max_pos.isdigit() and "Pos." in res.columns:
        res = res[pd.to_numeric(res["Pos."], errors="coerce") <= int(max_pos)]

    if vista_val == "por_juez":
        if min_pts != "NONE" and "Nota_Porcentaje" in res.columns:
            pts_num = pd.to_numeric(
                res["Nota_Porcentaje"].astype(str).str.replace(",", ".", regex=False),
                errors="coerce",
            )
            res = res[pts_num >= float(min_pts.replace(",", "."))]
        if extra != "NONE" and "Juez_Posicion" in res.columns:
            res = res[res["Juez_Posicion"].astype(str).str.strip().str.upper() == extra.upper()]
    else:
        if min_pts != "NONE" and "Score" in res.columns:
            pts_num = pd.to_numeric(
                res["Score"].astype(str).str.replace(",", ".", regex=False),
                errors="coerce",
            )
            res = res[pts_num >= float(min_pts.replace(",", "."))]

    if res.empty:
        return "Aviso;No hay filas de JJ. OO. que cumplan los filtros solicitados\n"
    return res.to_csv(sep=";", index=False)