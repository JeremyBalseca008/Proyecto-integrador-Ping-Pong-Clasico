import socket
from types import SimpleNamespace
from unittest.mock import patch

import server
import juego
import pygame


def ipv4(ip):
    return SimpleNamespace(family=socket.AF_INET, address=ip)


@patch("server.psutil.net_if_stats")
@patch("server.psutil.net_if_addrs")
@patch("server.ip_de_salida")
def test_red_interna(salida, direcciones, estados):
    salida.return_value = "10.0.2.15"
    direcciones.return_value = {
        "lo": [ipv4("127.0.0.1")],
        "enp0s3": [ipv4("10.0.2.15")],
        "enp0s8": [ipv4("10.20.0.11")],
        "apagado": [ipv4("192.168.1.2")],
    }
    estados.return_value = {
        nombre: SimpleNamespace(isup=nombre != "apagado")
        for nombre in direcciones.return_value
    }
    assert server.adaptadores_ipv4() == [
        ("enp0s8", "10.20.0.11"), ("enp0s3", "10.0.2.15")
    ]
    salida.return_value = None
    del direcciones.return_value["enp0s3"]
    assert server.adaptadores_ipv4() == [("enp0s8", "10.20.0.11")]
    del direcciones.return_value["enp0s8"]
    assert server.adaptadores_ipv4() == []


def test_selector():
    for tecla, cantidad, esperado in [
        (pygame.K_LEFT, 3, 2), (pygame.K_RIGHT, 3, 1),
        (pygame.K_RIGHT, 0, 0), (pygame.K_ESCAPE, 2, None)
    ]:
        evento = pygame.event.Event(pygame.KEYDOWN, key=tecla)
        with patch("pygame.event.get", return_value=[evento]):
            assert juego.cambiar_adaptador(0, cantidad) == esperado


if __name__ == "__main__":
    test_red_interna()
    test_selector()
    print("Pruebas de red correctas.")
