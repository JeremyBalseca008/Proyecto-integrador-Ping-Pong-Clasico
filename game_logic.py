# Reglas del juego
PUNTOS_PARA_GANAR = 5
MAX_RONDAS = 20


# Crea un diccionario con los datos de la partida.
def crear_estado():
    return {"puntos": [0, 0], "turno": 1, "rondas": 0}


# DF2: comprueba el formato y las opciones permitidas.
def validar_jugada(jugada):
    if not jugada.strip():
        return False, "Entrada vacia. Escribe I, C o D."
    if len(jugada) != 1 or not jugada.isalpha():
        return False, "Escribe una sola letra: I, C o D."
    if jugada.upper() not in ["I", "C", "D"]:
        return False, "Solo se permite I, C o D."
    return True, "Jugada valida."


# DF3: decide si la partida termina o continua.
def obtener_resultado(estado):
    p1 = estado["puntos"][0]
    p2 = estado["puntos"][1]
    if p1 < PUNTOS_PARA_GANAR and p2 < PUNTOS_PARA_GANAR and estado["rondas"] < MAX_RONDAS:
        return "Continua"
    elif p1 > p2:
        return "Gana el Jugador 1"
    elif p2 > p1:
        return "Gana el Jugador 2"
    else:
        return "Empate"


# DF1: procesa las dos jugadas de una ronda.
def procesar_ronda(estado, ataque, defensa):
    if obtener_resultado(estado) != "Continua":
        return "La partida ya termino."

    for jugada in [ataque, defensa]:
        valida, mensaje = validar_jugada(jugada)
        if not valida:
            return mensaje

    atacante = estado["turno"]
    if ataque.upper() != defensa.upper():
        # Los indices de la lista empiezan en cero.
        estado["puntos"][atacante - 1] += 1
        mensaje = "Punto para el Jugador " + str(atacante)
    else:
        mensaje = "Pelota devuelta. Sin punto."

    estado["rondas"] += 1
    # Si el atacante es 1, pasa a 2; si es 2, pasa a 1.
    estado["turno"] = 3 - atacante
    return mensaje
