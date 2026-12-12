import socket
from time import monotonic
from ipaddress import IPv4Address

import psutil

from game_logic import crear_estado, validar_jugada, procesar_ronda, obtener_resultado
from juego import pedir_jugada, mostrar_aviso, mostrar_espera, mostrar_sala, cambiar_adaptador, VERDE, ROJO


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


def ip_de_salida():
    # Esta ruta suele usar NAT en VirtualBox. No se envían datos.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ruta:
            ruta.connect(("192.0.2.1", 5000))
            return ruta.getsockname()[0]
    except OSError:
        return None


def adaptadores_ipv4():
    salida = ip_de_salida()
    estados = psutil.net_if_stats()
    internos = []
    otros = []
    for nombre, direcciones in psutil.net_if_addrs().items():
        if nombre not in estados or not estados[nombre].isup:
            continue
        for dato in direcciones:
            if dato.family != socket.AF_INET:
                continue
            ip = IPv4Address(dato.address)
            if ip.is_loopback or ip.is_unspecified or ip.is_multicast:
                continue
            # La red interna suele tener IP privada y carecer de puerta de enlace.
            if ip.is_private and not ip.is_link_local and dato.address != salida:
                internos.append((nombre, dato.address))
            else:
                otros.append((nombre, dato.address))
    return internos + otros


def esperar_cliente(servidor, pantalla):
    adaptadores = adaptadores_ipv4()
    indice = 0
    limite = monotonic() + 120
    servidor.settimeout(0.1)
    while monotonic() < limite:
        indice = cambiar_adaptador(indice, len(adaptadores))
        if indice is None:
            return None
        mostrar_sala(pantalla, adaptadores, indice)
        try:
            conexion, _ = servidor.accept()
            return conexion
        except socket.timeout:
            continue
    raise TimeoutError


# Abre el servidor TCP en el puerto 5000 y espera un cliente.
def iniciar_servidor(pantalla):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
            servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            servidor.bind(("0.0.0.0", 5000))
            servidor.listen(1)
            conexion = esperar_cliente(servidor, pantalla)
            if conexion is None:
                return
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
