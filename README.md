# Ping Pong clásico — Fase 5: Pruebas y manejo de errores

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo C

Ping Pong por turnos para dos jugadores, desarrollado en Python con una interfaz gráfica sencilla en Pygame. Tiene un modo local y un modo multijugador mediante sockets TCP.

## Integrantes

- Christopher Torres
- Gabriel Condor
- Jeremy Balseca

## Cómo ejecutarlo

Se necesita Python 3, Pygame y psutil. Abrir la terminal en la carpeta del proyecto y ejecutar:

```bash
python -m pip install -r requirements.txt
python juego.py
```

El menú aparece en una ventana gráfica. Se puede seleccionar una opción con el ratón o con las teclas 1, 2, 3 y 4.

### Modo local

1. Seleccionar **Jugar local**.
2. El atacante escribe `I` (izquierda), `C` (centro) o `D` (derecha) y presiona Enter.
3. El defensor elige una de las mismas zonas. Las entradas se ocultan con asteriscos.
4. Se muestra el resultado de la ronda y el marcador. Presionar Enter para continuar.
5. Al terminar, presionar Enter para volver al menú. Escape permite cancelar una partida o regresar al menú.

Si las zonas coinciden, la pelota es devuelta y nadie suma puntos. Si son diferentes, el atacante suma un punto. Los roles se alternan después de cada ronda válida. Gana quien llegue a cinco puntos; si se completan veinte rondas, gana quien tenga más puntos o se declara empate si tienen la misma puntuación. Una entrada inválida no modifica el marcador ni consume rondas.

### Modo multijugador

1. En el primer equipo, ejecutar `python juego.py` y elegir **Crear partida en red**.
2. En el segundo equipo, ejecutar el mismo programa, elegir **Unirse a partida en red** y reemplazar `127.0.0.1` por la IP que aparece en la pantalla de espera del primer equipo, sin añadir el puerto.
3. Jugar usando los mismos controles del modo local. El servidor procesa las jugadas y envía el marcador y los resultados al cliente.

Para probar en una sola computadora, abrir dos instancias y utilizar `127.0.0.1`. Para jugar en LAN, ambos equipos deben tener conectividad y permitir el puerto TCP 5000 en el cortafuegos. Si no aparece la IP o hay varias conexiones activas, consulta la IPv4 de la red compartida con `ipconfig` en Windows o `hostname -I` en Linux. Utilizar una red de confianza.

La ventana puede quedar sin responder durante una espera de red, ya que no se utilizan hilos. Los límites de espera son 120 segundos para aceptar una conexión, 10 para conectar y 180 para recibir datos.

### VirtualBox con NAT y red interna

En las dos máquinas virtuales del mismo anfitrión, abre **Configuración → Red**. Puedes conservar el adaptador 1 en **NAT**. Habilita el adaptador 2 en **Red interna**, con el mismo nombre de red en ambas máquinas y el cable conectado.

Si la red interna no tiene DHCP, asigna direcciones distintas en la misma subred. Por ejemplo, usa `192.168.50.10` para el servidor y `192.168.50.11` para el cliente, con máscara `255.255.255.0` y sin puerta de enlace en ese adaptador. Elige una subred distinta de NAT.

Al crear la partida, el juego prioriza las IPv4 privadas de adaptadores activos distintas de la IP de salida, que suele corresponder a NAT. El sistema invitado no indica de forma fiable el modo de VirtualBox. Usa las flechas izquierda y derecha para ver las demás IP y comprueba el nombre del adaptador con `ipconfig` o `ip -4 addr`. En el ejemplo, introduce `192.168.50.10` en el cliente. Las flechas solo cambian la dirección mostrada. El servidor escucha en todas las interfaces.

## Estructura del repositorio

| Archivo | Qué hace |
|---|---|
| [`juego.py`](juego.py) | Menú, interfaz de Pygame, entrada de jugadas y partida local. |
| [`game_logic.py`](game_logic.py) | Estado, validación, puntuación y resultado; sin `input` ni `print`. |
| [`server.py`](server.py) | Servidor TCP que recibe jugadas y aplica las mismas funciones de lógica. |
| [`client.py`](client.py) | Cliente TCP que envía jugadas y muestra resultados. |
| [`diseno/`](diseno/) | Diagramas originales de RAPTOR y arquitectura de red. |
| `requirements.txt` | Dependencias de Pygame y psutil. |
| `.gitignore` | Archivos que Git debe ignorar. |
| `LICENSE` | Licencia MIT. |

## Funciones y diagramas de la Fase 2

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `crear_estado()` | `game_logic.py` | Sin parámetros | Diccionario con puntos, turno y rondas | DF1 |
| `validar_jugada()` | `game_logic.py` | Jugada (texto) | Tupla: booleano y mensaje | DF2 |
| `obtener_resultado()` | `game_logic.py` | Estado | Texto: continuación, victoria de J1 o J2, o empate | DF3 |
| `procesar_ronda()` | `game_logic.py` | Estado, ataque y defensa | Mensaje; actualiza el diccionario si la ronda es válida | DF1, DF2, DF3 |
| `texto()` | `juego.py` | Pantalla, mensaje, posición Y, tamaño y color | Nada; dibuja texto | DF1 (interfaz) |
| `dibujar()` | `juego.py` | Pantalla, estado, ataque, defensa y atacante | Nada; dibuja la cancha y el marcador | DF1 (interfaz) |
| `pedir_texto()` | `juego.py` | Pantalla, pregunta, estado, oculto, inicial, aviso y color | Texto o `None` al cancelar | DF2 (entrada) |
| `pedir_jugada()` | `juego.py` | Pantalla, estado, jugador y rol | Jugada válida o `None` al cancelar | DF2 |
| `mostrar_aviso()` | `juego.py` | Pantalla, mensaje, estado, ataque, defensa, atacante y color | `True` para continuar o `False` para volver | DF1, DF3 |
| `jugar_local()` | `juego.py` | Pantalla | Nada; ejecuta la partida local | DF1 |
| `mostrar_menu()` | `juego.py` | Pantalla | Opción elegida (texto) | DF1 |
| `mostrar_espera()` | `juego.py` | Pantalla, mensaje y estado opcional | Nada; dibuja un aviso | Arquitectura de red |
| `main()` | `juego.py` | Sin parámetros | Nada; controla el menú principal | DF1 |
| `enviar()` | `server.py` | Conexión y texto | Nada; envía los datos | Arquitectura de red |
| `pedir_movimiento()` | `server.py` | Conexión, archivo, pantalla, estado, jugador y rol | Jugada válida; puede generar un error al cancelar o desconectarse | DF2 |
| `jugar_red()` | `server.py` | Conexión, archivo y pantalla | Nada; procesa y comunica la partida | DF1, DF3 |
| `iniciar_servidor()` | `server.py` | Pantalla | Nada; abre el servidor y espera al cliente | Arquitectura de red |
| `iniciar_cliente()` | `client.py` | IP y pantalla | Nada; envía jugadas y muestra resultados | Arquitectura de red |

Diagramas originales: [DF1 – Partida](diseno/DF1_partida.rap), [DF2 – Validación](diseno/DF2_validacion.rap), [DF3 – Fin](diseno/DF3_fin.rap) y [Arquitectura](diseno/arquitectura.drawio).

## Cambios desde la Fase 3

- Se incorporó el modo local completo, con el ciclo de ataque y defensa del DF1.
- Se recuperaron las opciones I, C y D del diseño original y la validación del DF2.
- Se añadió el empate del DF3. Para permitirlo, la partida tiene un máximo de veinte rondas, además de la meta de cinco puntos.
- Se organizó el estado en un diccionario con una lista de puntuaciones, el turno y el número de rondas.
- Se separaron las reglas de la interfaz. El servidor utiliza las mismas funciones de `game_logic.py` que el modo local.
- Se simplificó la interfaz a un menú, una cancha estática, un marcador y un campo de entrada en Pygame. El puerto predeterminado es 5000, en lugar del 5555 del diagrama original.

## Cambios de la Fase 5

- Validación de opciones numéricas del menú mediante `try/except ValueError`.
- Mensajes específicos para entradas vacías, formatos incorrectos y jugadas fuera de las reglas.
- Validación de la dirección IPv4 antes de conectar.
- Detección de la desconexión del cliente mediante lectura vacía y `except ConnectionError`; cierre ordenado de sockets.
- Se mantienen las reglas, los controles, la interfaz y el puerto TCP de la Fase 4.

## Contenidos de Lógica de Programación

Se aplican variables, tipos de datos, operadores, condicionales (`if`, `elif`, `else`), ciclos `while` y `for`, listas, diccionarios, tuplas y funciones con parámetros. No se definen clases propias ni se usan hilos, colas, funciones lambda o JSON. Las bibliotecas Pygame y socket permiten implementar la gráfica y la red; también se utilizan excepciones y `with` para manejar conexiones y cerrar recursos.

## Ingeniería y Pensamiento Humano (HSE-101)

El diseño busca facilitar la interacción del usuario mediante principios de percepción, atención, memoria y diseño centrado en el usuario, relacionados con el material de Human Systems Engineering de Arizona State University (ASU).

| Elemento de la interfaz | Propósito |
|---|---|
| Paletas celeste y naranja | Diferenciar a los jugadores visualmente. |
| Marcador grande y turno escrito | Facilitar la lectura y dirigir la atención. |
| Instrucciones I/C/D visibles | Reducir la necesidad de memorizar opciones. |
| Mensajes rojos de error y verdes de resultado, acompañados de texto | Dar retroalimentación clara sin depender solamente del color. |
| Jugadas ocultas con asteriscos | Evitar revelar las decisiones al adversario antes de terminar la ronda. |
| Menú de cuatro opciones | Facilitar la navegación mediante ratón o teclado. |

Estas son decisiones de diseño; todavía no se ha realizado un estudio de usabilidad con usuarios reales.

## Pruebas y demostración

| Caso | Resultado esperado |
|---|---|
| `II` | Error de formato; se solicita otra jugada. |
| `X` | Error de reglas; se solicita otra jugada. |
| `i` | Jugada válida, convertida a mayúscula al aceptarse. |
| Ataque I, defensa D | Punto para el atacante. |
| Ataque C, defensa C | Pelota devuelta, sin punto. |
| Marcador 5–0 o 0–5 | Victoria del jugador correspondiente. |
| Marcador 0–0 tras 20 rondas | Empate. |
| Dos instancias TCP | Ambos jugadores reciben el resultado del servidor. |

La revisión de este ZIP comprobó la sintaxis de los cuatro archivos, la validación de formato y reglas, las victorias de ambos jugadores, el empate, la conservación del estado ante jugadas inválidas y el bloqueo de cambios al finalizar. También se completaron partidas locales con la interacción gráfica simulada y una partida con sockets TCP reales en localhost, incluyendo una jugada inválida del cliente y la sincronización de los resultados. No se verificó la interfaz gráfica real porque Pygame no estaba instalado en el entorno de revisión. Falta comprobar la conexión entre dos equipos físicos.

### Comprobaciones de la Fase 5

Se comprobaron victorias de ambos jugadores, empate, entradas inválidas, entrada vacía, menú inválido, salida del menú y validación de IP. Las funciones del menú se probaron con eventos Pygame simulados. La desconexión se comprobó con sockets TCP reales en localhost después de una ronda, sin excepciones sin manejar. Falta verificar la interfaz gráfica real y la partida entre las dos máquinas virtuales.

## Video demostrativo final

[https://mailinternacionaledu-my.sharepoint.com/:f:/g/personal/jebalsecaba_uide_edu_ec/IgAYimwW_-NSTo5w9Il1IWVDAZuDTmfdble2O0w8WND6U2I?e=TRt3zd](https://drive.google.com/file/d/1zwY_UJ53JJ4FBFKTeOHXJlxdW5FvrMG0/view?usp=sharing)

## Video de avance

[Ver video de avance](https://mailinternacionaledu-my.sharepoint.com/:v:/g/personal/jebalsecaba_uide_edu_ec/IQDoOWjk_2XnR4EV76-7P1XPAT4kaWXMntBqr1Ri84Su3TM?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=KDnrXg)

## Licencia

El proyecto se distribuye bajo la licencia [MIT](LICENSE). Las bibliotecas externas mantienen sus propias licencias.

## Declaración de autoría

El proyecto corresponde a los tres integrantes. El equipo aportó el diseño original, los diagramas y el código previo. La adaptación a la versión actual contó con asistencia de IA, indicada a continuación. El equipo debe confirmar sus modificaciones manuales y la revisión final antes de entregar.

## Créditos

| Recurso | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python y socket | [Python Software Foundation](https://www.python.org/) | Código Python y comunicación TCP | PSF License |
| Pygame | [Comunidad de Pygame](https://www.pygame.org/docs/) | Interfaz en `juego.py` | LGPL 2.1 |
| psutil | [Giampaolo Rodola](https://github.com/giampaolo/psutil) | Adaptadores activos en `server.py` | BSD-3-Clause |
| Diagramas RAPTOR y arquitectura | Equipo, RAPTOR y draw.io | `diseno/` | MIT para los aportes propios |

### Uso de IA

| Herramienta | Para qué se utilizó | Revisión y aportes del equipo |
|---|---|---|
| ChatGPT (OpenAI) | Adaptación de la lógica por turnos, ayuda con documentación y revisión; ajustes de validación y manejo de errores para la Fase 5. | El equipo facilitó el diseño, el código y el temario, solicitó los ajustes de la interfaz y añadió el enlace del video.|
| Gemini / asistente de IA | Revisión del diseño según el informe de Fase 2. | Ajustes documentados en ese informe. |
