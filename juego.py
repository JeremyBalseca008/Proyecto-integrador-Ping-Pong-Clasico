import pygame
from ipaddress import IPv4Address
from game_logic import crear_estado, validar_jugada, procesar_ronda, obtener_resultado

# Colores para identificar jugadores y mensajes.
BLANCO = (255, 255, 255)
NEGRO = (25, 25, 25)
AZUL = (35, 100, 170)
NARANJA = (185, 90, 0)
VERDE = (35, 105, 65)
ROJO = (180, 35, 35)
GRIS = (235, 235, 235)
COLORES = [AZUL, NARANJA]


# Escribe un texto centrado en la pantalla.
def texto(pantalla, mensaje, y, tamano=24, color=NEGRO):
    fuente = pygame.font.SysFont("Arial", tamano)
    imagen = fuente.render(mensaje, True, color)
    pantalla.blit(imagen, (300 - imagen.get_width() // 2, y))


# Dibuja el marcador, las zonas y las dos paletas.
def dibujar(pantalla, estado, ataque="C", defensa="C", atacante=1):
    pantalla.fill(GRIS)
    texto(pantalla, "PING PONG", 10, 30)
    texto(pantalla, "J1: " + str(estado["puntos"][0]) +
          "        J2: " + str(estado["puntos"][1]), 48, 30)
    texto(pantalla, "Rondas: " + str(estado["rondas"]) + "/20", 84, 20)
    pygame.draw.rect(pantalla, VERDE, (50, 115, 500, 210))
    pygame.draw.line(pantalla, BLANCO, (300, 115), (300, 325), 2)
    for y in [185, 255]:
        pygame.draw.line(pantalla, BLANCO, (50, y), (550, y))
    zonas = {"I": 150, "C": 220, "D": 290}
    for letra in zonas:
        texto(pantalla, letra, zonas[letra] - 25, 16, BLANCO)

    # Las paletas muestran las elecciones al terminar la ronda.
    if atacante == 1:
        y1 = zonas[ataque]
        y2 = zonas[defensa]
    else:
        y1 = zonas[defensa]
        y2 = zonas[ataque]
    pygame.draw.rect(pantalla, (135, 206, 250), (65, y1 - 20, 14, 40))
    pygame.draw.rect(pantalla, (255, 165, 0), (521, y2 - 20, 14, 40))
    pygame.draw.circle(pantalla, BLANCO, (300, zonas[ataque]), 8)
    texto(pantalla, "I = Izquierda    C = Centro    D = Derecha", 332, 20)


# Lee texto desde la ventana. Enter confirma y Escape cancela.
def pedir_texto(pantalla, pregunta, estado=None, oculto=False, inicial="", aviso="", color=NEGRO):
    entrada = inicial
    reloj = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                raise SystemExit
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return None
                elif evento.key == pygame.K_RETURN:
                    return entrada
                elif evento.key == pygame.K_BACKSPACE:
                    entrada = entrada[:-1]
                elif evento.unicode.isprintable() and len(entrada) < 40:
                    entrada += evento.unicode

        if estado is None:
            pantalla.fill(GRIS)
            texto(pantalla, "PING PONG - Conexion", 30, 30)
        else:
            dibujar(pantalla, estado)
        texto(pantalla, pregunta, 360, 24, color)
        pygame.draw.rect(pantalla, BLANCO, (100, 394, 400, 35))
        pygame.draw.rect(pantalla, NEGRO, (100, 394, 400, 35), 1)
        if oculto:
            texto(pantalla, "*" * len(entrada), 400, 20)
        else:
            texto(pantalla, entrada, 400, 20)
        texto(pantalla, aviso, 437, 20, ROJO)
        texto(pantalla, "Enter: confirmar     Esc: volver", 475, 18)
        pygame.display.flip()
        reloj.tick(30)


# DF2: repite la pregunta hasta recibir una jugada valida.
def pedir_jugada(pantalla, estado, jugador, rol):
    aviso = ""
    while True:
        pregunta = "Jugador " + str(jugador) + " - " + rol + " (I/C/D)"
        jugada = pedir_texto(pantalla, pregunta, estado, True, "", aviso,
                            COLORES[jugador - 1])
        if jugada is None:
            return None
        valida, aviso = validar_jugada(jugada)
        if valida:
            return jugada.upper()


# Muestra una ronda, un resultado o un aviso de conexion.
def mostrar_aviso(pantalla, mensaje, estado=None, ataque="C", defensa="C", atacante=1, color=NEGRO):
    if estado is None:
        pantalla.fill(GRIS)
        texto(pantalla, "PING PONG", 35, 30)
    else:
        dibujar(pantalla, estado, ataque, defensa, atacante)
    texto(pantalla, mensaje, 365, 23, color)
    texto(pantalla, "Enter: continuar     Esc: volver", 450, 20)
    pygame.display.flip()
    reloj = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                raise SystemExit
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    return True
                if evento.key == pygame.K_ESCAPE:
                    return False
        reloj.tick(30)


# DF1: los jugadores se turnan hasta terminar la partida.
def jugar_local(pantalla):
    estado = crear_estado()
    while obtener_resultado(estado) == "Continua":
        atacante = estado["turno"]
        ataque = pedir_jugada(pantalla, estado, atacante, "Ataque")
        if ataque is None:
            return
        defensa = pedir_jugada(pantalla, estado, 3 - atacante, "Defensa")
        if defensa is None:
            return
        mensaje = procesar_ronda(estado, ataque, defensa)
        if not mostrar_aviso(pantalla, mensaje, estado, ataque, defensa, atacante, VERDE):
            return
    mostrar_aviso(pantalla, obtener_resultado(estado), estado, ataque, defensa, atacante, VERDE)


# Menu grafico: se puede seleccionar con el raton o con 1, 2, 3 y 4.
def mostrar_menu(pantalla):
    opciones = ["1. Jugar local", "2. Crear partida en red", "3. Unirse a partida en red", "4. Salir"]
    colores = [AZUL, VERDE, NARANJA, (90, 90, 90)]
    botones = []
    for i in range(4):
        botones.append(pygame.Rect(120, 115 + i * 65, 360, 48))
    reloj = pygame.time.Clock()
    aviso = ""
    while True:
        pantalla.fill(GRIS)
        texto(pantalla, "PING PONG", 30, 42)
        texto(pantalla, "Elige una opcion", 83, 22)
        for i in range(4):
            pygame.draw.rect(pantalla, colores[i], botones[i])
            texto(pantalla, opciones[i], 125 + i * 65, 24, BLANCO)
        texto(pantalla, "Gana con 5 puntos. Maximo 20 rondas.", 405, 21)
        texto(pantalla, "Proyecto integrador - UIDE", 453, 20)
        texto(pantalla, aviso, 480, 18, ROJO)
        pygame.display.flip()
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "4"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return "4"
                if evento.unicode.isprintable() or evento.key == pygame.K_RETURN:
                    try:
                        opcion = int(evento.unicode)
                        if opcion in [1, 2, 3, 4]:
                            return str(opcion)
                        aviso = "Elige una opcion del 1 al 4."
                    except ValueError:
                        aviso = "Escribe un numero del 1 al 4."
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for i in range(4):
                    if botones[i].collidepoint(evento.pos):
                        return str(i + 1)
        reloj.tick(30)


def cambiar_adaptador(indice, cantidad):
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            raise SystemExit
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                return None
            if cantidad and evento.key == pygame.K_RIGHT:
                indice = (indice + 1) % cantidad
            if cantidad and evento.key == pygame.K_LEFT:
                indice = (indice - 1) % cantidad
    return indice


def mostrar_sala(pantalla, adaptadores, indice):
    pantalla.fill(GRIS)
    texto(pantalla, "Partida en red", 50, 32)
    if adaptadores:
        nombre, ip = adaptadores[indice]
        if len(nombre) > 36:
            nombre = nombre[:22] + "..." + nombre[-11:]
        texto(pantalla, f"Adaptador {indice + 1}/{len(adaptadores)} · {nombre}", 120, 18)
        texto(pantalla, ip, 160, 40, VERDE)
        if len(adaptadores) > 1:
            texto(pantalla, "Flechas izquierda y derecha para cambiar de IP", 225, 19, AZUL)
        texto(pantalla, "Elige la IP de la red que comparten ambos equipos.", 275, 19)
        texto(pantalla, 'Ingresa esa IP en "Unirse a partida en red".', 305, 19)
    else:
        texto(pantalla, "No se pudo detectar la IP local.", 195, 24, ROJO)
        texto(pantalla, "Consulta la IPv4 en los ajustes de red del equipo.", 250, 20)
    texto(pantalla, "Esperando al Jugador 2 (puerto 5000)...", 385, 20)
    texto(pantalla, "Esc para volver al menú", 440, 18)
    pygame.display.flip()


# Dibuja un mensaje antes de esperar datos por la red.
def mostrar_espera(pantalla, mensaje, estado=None):
    if estado is None:
        pantalla.fill(GRIS)
        texto(pantalla, "Modo en red", 80, 32)
    else:
        dibujar(pantalla, estado)
    texto(pantalla, mensaje, 365, 20)
    pygame.display.flip()


# Solicita una direccion IPv4 valida antes de conectar.
def pedir_ip(pantalla):
    aviso = ""
    inicial = "127.0.0.1"
    while True:
        ip = pedir_texto(pantalla, "IP del servidor", inicial=inicial, aviso=aviso)
        if ip is None:
            return None
        try:
            return str(IPv4Address(ip.strip()))
        except ValueError:
            aviso = "Escribe una IP valida, ej. 192.168.1.10."
            inicial = ip


# Inicia Pygame y mantiene activo el menu principal.
def main():
    pygame.init()
    pantalla = pygame.display.set_mode((600, 510))
    pygame.display.set_caption("Ping Pong")
    try:
        while True:
            opcion = mostrar_menu(pantalla)
            if opcion == "1":
                jugar_local(pantalla)
            elif opcion == "2":
                from server import iniciar_servidor
                iniciar_servidor(pantalla)
            elif opcion == "3":
                from client import iniciar_cliente
                ip = pedir_ip(pantalla)
                if ip is not None:
                    iniciar_cliente(ip, pantalla)
            elif opcion == "4":
                break
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
