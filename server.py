import socket
from ipaddress import IPv4Address
from game_logic import crear_estado, validar_jugada, procesar_ronda, obtener_resultado
from juego import pedir_jugada, mostrar_aviso, mostrar_espera, mostrar_sala, VERDE, ROJO


# Envia mensajes de texto separados por saltos de linea.
def enviar(conexion, texto):
    conexion.sendall((texto + "\n").encode())


# El jugador 1 usa la ventana local; el jugador 2 usa la red.
def pedir_movimiento(conexion, archivo, pantalla, estado, jugador, rol):
    if jugador == 1:
        jugada = pedir_jugada(pantalla, estado, jugador, rol)
        if jugada is None:
            raise EOFError("Partida cancelada.")
        return jugada
    while True:
        enviar(conexion, "P|" + rol)
        mostrar_espera(pantalla, "Esperando al Jugador 2...", estado)
        linea = archivo.readline()
        if linea == "":
            raise ConnectionError("El cliente se desconecto.")
        jugada = linea.rstrip("\r\n")
        valida, mensaje = validar_jugada(jugada)
        if valida:
            return jugada.upper()
        enviar(conexion, "M|" + mensaje)


# Ejecuta las mismas reglas del modo local, sin repetir la logica.
def jugar_red(conexion, archivo, pantalla):
    estado = crear_estado()
    while obtener_resultado(estado) == "Continua":
        atacante = estado["turno"]
        ataque = pedir_movimiento(conexion, archivo, pantalla, estado, atacante, "Ataque")
        defensa = pedir_movimiento(conexion, archivo, pantalla, estado, 3 - atacante, "Defensa")
        mensaje = procesar_ronda(estado, ataque, defensa)
        # Se envia el marcador y las elecciones como texto separado por |.
        datos = [estado["puntos"][0], estado["puntos"][1], estado["turno"],
                 estado["rondas"], ataque, defensa, atacante, mensaje]
        texto = "S"
        for dato in datos:
            texto += "|" + str(dato)
        enviar(conexion, texto)
        if not mostrar_aviso(pantalla, mensaje, estado, ataque, defensa, atacante, VERDE):
            raise EOFError("Partida cancelada.")
    resultado = obtener_resultado(estado)
    enviar(conexion, "F|" + resultado)
    mostrar_aviso(pantalla, resultado, estado, ataque, defensa, atacante, VERDE)


def obtener_ip_local():
    # Consultar la ruta predeterminada con UDP no envía ningún paquete.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ruta:
            ruta.connect(("192.0.2.1", 5000))
            ip = IPv4Address(ruta.getsockname()[0])
            if not ip.is_loopback and not ip.is_unspecified:
                return str(ip)
    except OSError:
        pass

    # Una red aislada puede funcionar sin ruta predeterminada.
    try:
        for direccion in socket.gethostbyname_ex(socket.gethostname())[2]:
            ip = IPv4Address(direccion)
            if not ip.is_loopback and not ip.is_unspecified:
                return str(ip)
    except OSError:
        pass
    return None


# Abre el servidor TCP en el puerto 5000 y espera un cliente.
def iniciar_servidor(pantalla):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
            servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            servidor.bind(("0.0.0.0", 5000))
            servidor.listen(1)
            servidor.settimeout(120)
            mostrar_sala(pantalla, obtener_ip_local())
            conexion, direccion = servidor.accept()
            with conexion, conexion.makefile("r", encoding="utf-8") as archivo:
                conexion.settimeout(180)
                jugar_red(conexion, archivo, pantalla)
    except ConnectionError:
        mostrar_aviso(pantalla, "El cliente se desconecto.", color=ROJO)
    except EOFError:
        mostrar_aviso(pantalla, "Partida cancelada.", color=ROJO)
    except TimeoutError:
        mostrar_aviso(pantalla, "Tiempo de espera agotado. Intenta de nuevo.", color=ROJO)
    except (OSError, UnicodeError):
        mostrar_aviso(pantalla, "Error de conexion. Revisa la red.", color=ROJO)
