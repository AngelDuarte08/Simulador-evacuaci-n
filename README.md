# Simulación de evacuación con agentes inteligentes

Proyecto final de **Fundamentos de Inteligencia Artificial**.

Un piso de oficinas se incendia y 140 personas tienen que salir. Cada persona es un
**agente** que percibe el fuego y el humo, decide por dónde ir y se mueve. La simulación
se ve en una ventana gráfica (pygame) y permite comparar dos tipos de agente en el
mismo escenario:

- **Agente A\*** (búsqueda informada, basado en objetivos): planea la ruta más segura a
  cualquiera de las 4 salidas y la recalcula cuando el fuego o la multitud la bloquean.
- **Agente reactivo simple**: en cada paso sólo elige la celda vecina que más lo acerca en
  línea recta a la salida más cercana. Se queda atorado detrás de los muros.

![Ventana de la simulación](capturas/astar_medio.png)

## Requisitos

- Python 3.10 o superior
- pygame (se instala con `requirements.txt`)

## Cómo ejecutar

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

Opciones de línea de comandos:

```bash
python main.py --modo Reactivo          # empezar con el agente reactivo
python main.py --semilla 42             # escenario reproducible
python main.py --captura img.png --ticks 30   # guardar una imagen sin abrir ventana
```

## Controles

| Acción | Tecla / mouse |
|---|---|
| Iniciar / pausar | Espacio |
| Avanzar un paso | N o flecha derecha |
| Nuevo escenario | R |
| Cambiar agente (A* / reactivo) en el mismo escenario | M |
| Mostrar u ocultar rutas A* | P |
| Velocidad (x1, x2, x4, x8) | + / - |
| Número de personas (se reinicia) | flechas arriba / abajo |
| Iniciar fuego en una celda | clic izquierdo |
| Poner / quitar obstáculo | clic derecho |
| Guardar captura de pantalla | S |
| Salir | Esc |

El panel lateral tiene los mismos botones y muestra el tiempo, las personas dentro, a
salvo y víctimas, el porcentaje de éxito, el tiempo promedio de salida, cuántas búsquedas
A* se hicieron, los nodos expandidos y una gráfica en vivo.

## Técnicas de IA utilizadas

**Agente inteligente.** Cada persona sigue el ciclo *percibir → decidir → actuar* en cada
tick (0.5 s simulados). El entorno es dinámico, estocástico, discreto y multiagente.

**Búsqueda A\*.** `f(n) = g(n) + h(n)`, donde `h(n)` es la distancia octil a la salida más
cercana (movimiento en 8 direcciones: recto = 1, diagonal = √2). Es una heurística
admisible, así que A* encuentra la ruta de menor costo. El costo de cada paso suma:

| Término | Valor |
|---|---|
| Distancia | 1 recto, √2 diagonal |
| Peligro (humo) | 12 ÷ distancia al fuego (hasta 3 celdas) |
| Multitud | +4 si la celda está ocupada (cuando la persona lleva 3 ticks atorada) |
| Fuego | celda prohibida |

La ruta se recalcula si el fuego la bloquea, si la persona está atorada o cada 20 ticks.

**Autómata celular.** El fuego se propaga: cada celda en llamas enciende a cada vecina
(4 direcciones) con probabilidad 0.045 por tick.

**BFS multi-origen.** Desde todas las celdas en llamas se calcula la distancia al fuego
hasta 3 celdas. Eso es el humo: frena a las personas a la mitad y encarece la ruta en A*.

**Factor humano.** Cada persona tarda de 0 a 10 s en reaccionar a la alarma y camina a una
velocidad distinta. Sólo cabe una persona por celda, así que se forman filas en puertas
y salidas.

## Resultados

Promedio de 6 escenarios (semillas 0 a 5), 140 personas cada uno:

| | A* | Reactivo |
|---|---|---|
| A salvo | 99.6 % (837 de 840) | 43.7 % (367 de 840) |
| Víctimas del fuego | 0.4 % | 55 % |
| Tiempo para vaciar el edificio | ~35 s | no lo vacía (245–300 s) |

## Estructura del proyecto

| Archivo | Qué hace |
|---|---|
| `config.py` | Parámetros: personas, propagación del fuego, penalizaciones, colores |
| `mapa.py` | Plano del edificio como texto (`#` muro, `M` mueble, `.` piso, `E` salida) y vecinos de cada celda |
| `busqueda.py` | Algoritmo A* con cola de prioridad y heurística octil |
| `fuego.py` | Autómata celular del fuego y mapa de peligro (BFS) |
| `agente.py` | Agentes: percibir, decidir (A* o reactivo) y actuar |
| `simulacion.py` | Motor: avanza el mundo tick por tick y lleva estadísticas |
| `interfaz.py` | Dibujo con pygame: mapa, fuego, humo, personas, panel y gráfica |
| `main.py` | Ventana, eventos de teclado y mouse, ciclo principal y capturas |
| `capturas/` | Imágenes de la simulación usadas en la presentación |

Para experimentar, cambia los valores de `config.py` (por ejemplo `PROB_PROPAGACION` o
`NUM_PERSONAS`) o edita el plano `PLANO` en `mapa.py`.
