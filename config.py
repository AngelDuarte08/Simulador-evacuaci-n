"""
config.py
---------
Parámetros globales de la simulación: tamaños, colores y valores
que controlan el comportamiento del fuego y de las personas.
Cambiar estos valores permite experimentar sin tocar la lógica.
"""

# ----------------------------- Ventana ------------------------------
TAM_CELDA = 24          # pixeles por celda de la cuadrícula
ANCHO_PANEL = 330       # ancho del panel lateral de información
FPS = 60                # cuadros por segundo de la ventana

# ---------------------------- Simulación ----------------------------
NUM_PERSONAS = 140            # personas al iniciar
TICKS_POR_SEGUNDO = 6         # ticks que se dibujan por segundo real (velocidad x1)
SEGUNDOS_POR_TICK = 0.5       # tiempo simulado que representa cada tick
PROB_PROPAGACION = 0.045      # prob. de que el fuego pase a una celda vecina en cada tick
RADIO_HUMO = 3                # celdas alrededor del fuego que se consideran peligrosas
PENALIZACION_PELIGRO = 12.0   # costo extra (A*) por estar junto al fuego
PENALIZACION_OCUPADA = 4.0    # costo extra por celda ocupada por otra persona
TICKS_REPLANEAR = 20          # cada cuántos ticks un agente revisa su ruta
ESPERA_MAX = 3                # ticks bloqueado antes de buscar ruta alterna
TICKS_SIN_FUEGO = 0           # ticks antes de que aparezca el fuego (0 = desde el inicio)
REACCION_MAX = 10.0           # segundos máximos que tarda alguien en reaccionar a la alarma
TIEMPO_MAX = 300              # segundos simulados máximos (los que sigan dentro quedan atrapados)

# ------------------------------ Colores -----------------------------
C_FONDO = (24, 26, 33)
C_PISO = (236, 233, 226)
C_PISO_ALT = (228, 225, 217)
C_MURO = (52, 56, 68)
C_MUEBLE = (150, 120, 90)
C_SALIDA = (46, 170, 90)
C_FUEGO = [(255, 90, 30), (255, 140, 30), (230, 50, 20)]
C_HUMO = (120, 120, 120)
C_PERSONA = (40, 110, 220)
C_PERSONA_HUMO = (150, 90, 200)
C_RUTA = (40, 110, 220)
C_VICTIMA = (90, 20, 20)

C_PANEL = (32, 35, 44)
C_TEXTO = (230, 232, 238)
C_TEXTO_SUAVE = (150, 156, 170)
C_ACENTO = (90, 160, 255)
C_BOTON = (52, 58, 74)
C_BOTON_HOVER = (70, 78, 100)
C_VERDE = (70, 200, 120)
C_ROJO = (240, 90, 80)
C_AMARILLO = (240, 200, 80)
