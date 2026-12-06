DISCIPLINAS_FEI = {
    "1": "salto",      # -> ranking_fei_jumping_<anio>.csv
    "2": "doma",       # -> ranking_fei_dressage_<anio>.csv
    "3": "concurso",   # -> ranking_fei_eventing_<anio>.csv
}


def _pedir_opcional(mensaje: str) -> str:
    valor = input(mensaje).strip()
    return valor if valor else "NONE"


def param_objetos_fei() -> tuple[str, ...]:
    print("\n--- HÍPICA · FEI ---")
    print("1. Ranking")
    print("2. Juegos Olímpicos (París 2024 - Doma GP)")
    opcion = input("Elige una opción [1]: ").strip() or "1"

    if opcion == "2":
        print("\nFormato de resultados JJ. OO.:")
        print("1. Puntuación media (una fila por jinete)")
        print("2. Detalle por juez (una fila por jinete y juez)")
        vista_op = input("Elige formato [1]: ").strip() or "1"
        vista = "por_juez" if vista_op == "2" else "media"

        pais = _pedir_opcional("País (ej. ESP, GER, FRA) o Enter para omitir: ")
        if pais != "NONE":
            pais = pais.upper()

        max_pos = _pedir_opcional("Posición máxima (ej. 10) o Enter para omitir: ")
        min_pts = _pedir_opcional("Nota/Score mínimo (ej. 75.0) o Enter para omitir: ")

        extra = "NONE"
        if vista == "por_juez":
            extra = _pedir_opcional("Posición de juez (K, E, H, C, M, B, F) o Enter para omitir: ")
            if extra != "NONE":
                extra = extra.upper()

        # partes[2] = "jjoo" -> partes[3:-1] = (vista, pais, max_pos, min_pts, extra)
        return ("jjoo", vista, pais, max_pos, min_pts, extra)

    print("\nDisciplina del ranking:")
    print("1. Salto")
    print("2. Doma")
    print("3. Concurso")
    disc_op = input("Elige disciplina [1]: ").strip() or "1"
    disciplina = DISCIPLINAS_FEI.get(disc_op, "salto")

    anio = _pedir_opcional("Año [2026]: ")
    if anio == "NONE":
        anio = "2026"

    pais = _pedir_opcional("País NF (ej. ESP, GER, FRA) o Enter para omitir: ")
    if pais != "NONE":
        pais = pais.upper()

    max_pos = _pedir_opcional("Posición máxima (ej. 10) o Enter para omitir: ")
    min_pts = _pedir_opcional("Puntos mínimos (ej. 1500) o Enter para omitir: ")

    caballo = "NONE"
    if disciplina == "doma":
        caballo = _pedir_opcional("Nombre de caballo (parcial) o Enter para omitir: ")

    # partes[2] = "ranking", partes[3] = disciplina -> partes[4:-1] = (anio, pais, max_pos, min_pts, caballo)
    return ("ranking", disciplina, anio, pais, max_pos, min_pts, caballo)