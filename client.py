import socket
from server import enviar
from juego import pedir_texto, mostrar_aviso, mostrar_espera, NARANJA, VERDE, ROJO
from game_logic import crear_estado


# Se conecta y muestra las preguntas y los resultados del servidor.
def iniciar_cliente(ip, pantalla):
    estado = crear_estado()
    aviso = ""
    ataque, defensa, atacante = "C", "C", 1
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conexion:
            conexion.settimeout(10)
            mostrar_espera(pantalla, "Conectando al servidor...")
            conexion.connect((ip, 5000))
            conexion.settimeout(180)
            with conexion.makefile("r", encoding="utf-8") as archivo:
                while True:
                    mostrar_espera(pantalla, "Esperando al servidor...", estado)
                    linea = archivo.readline()
                    if linea == "":
                        raise EOFError("Conexion cerrada.")
                    partes = linea.rstrip("\r\n").split("|")
                    tipo = partes[0]
                    if tipo == "P":
                        jugada = pedir_texto(pantalla, "Jugador 2 - " + partes[1] + " (I/C/D)",
                                             estado, True, "", aviso, NARANJA)
                        if jugada is None:
                            return
                        enviar(conexion, jugada)
                        aviso = ""
                    elif tipo == "M":
                        aviso = partes[1]
                    elif tipo == "S":
                        # Recupera el estado enviado por el servidor.
                        estado["puntos"] = [int(partes[1]), int(partes[2])]
                        estado["turno"] = int(partes[3])
                        estado["rondas"] = int(partes[4])
                        ataque, defensa, atacante = partes[5], partes[6], int(partes[7])
                        if not mostrar_aviso(pantalla, partes[8], estado, ataque, defensa, atacante, VERDE):
                            return
                    elif tipo == "F":
                        mostrar_aviso(pantalla, partes[1], estado, ataque, defensa, atacante, VERDE)
                        return
    except (OSError, EOFError, ValueError, IndexError):
        mostrar_aviso(pantalla, "No se pudo conectar o se perdio la conexion.", color=ROJO)
