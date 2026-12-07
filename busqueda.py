"""
busqueda.py
-----------
Algoritmo de búsqueda informada A* (A estrella).

A* explora el espacio de estados (las celdas del edificio) usando
    f(n) = g(n) + h(n)
donde
    g(n) = costo real acumulado desde el inicio hasta n
    h(n) = heurística: estimación del costo desde n hasta la salida

Usamos la distancia "octil" a la salida MÁS CERCANA como heurística.
Como nunca sobreestima el costo real, es ADMISIBLE y A* garantiza
encontrar la ruta de menor costo.

El costo de cada paso NO es sólo la distancia: se suma una penalización
por cercanía al fuego/humo y por celdas ocupadas. Así el agente prefiere
rutas seguras aunque sean un poco más largas.
"""

import heapq
import math

RAIZ2 = math.sqrt(2)


def distancia_octil(a, b):
    """Distancia mínima en una cuadrícula con movimientos en 8 direcciones."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return (dx + dy) + (RAIZ2 - 2) * min(dx, dy)


def heuristica(celda, salidas):
    """h(n): distancia octil a la salida más cercana."""
    return min(distancia_octil(celda, s) for s in salidas)


def a_estrella(mapa, inicio, salidas, bloqueadas=frozenset(), costo_extra=None):
    """
    Busca la ruta de menor costo desde 'inicio' hasta CUALQUIER salida.

    Parámetros
    ----------
    mapa        : objeto Mapa (sabe qué celdas son transitables)
    inicio      : (x, y) posición del agente
    salidas     : lista de celdas meta
    bloqueadas  : celdas prohibidas (las que están en llamas)
    costo_extra : función(celda) -> costo adicional (peligro, multitud)

    Regresa
    -------
    (ruta, nodos_expandidos)   ruta = lista de celdas sin incluir el inicio
                               o None si no existe camino.
    """
    metas = set(salidas)
    if not metas:
        return None, 0

    contador = 0                       # desempate estable en el heap
    abierta = [(heuristica(inicio, salidas), 0.0, contador, inicio)]
    padre = {inicio: None}
    g = {inicio: 0.0}
    cerrada = set()
    expandidos = 0

    while abierta:
        f, g_actual, _, actual = heapq.heappop(abierta)
        if actual in cerrada:
            continue
        cerrada.add(actual)
        expandidos += 1

        # Prueba de meta
        if actual in metas:
            ruta = []
            while actual != inicio:
                ruta.append(actual)
                actual = padre[actual]
            ruta.reverse()
            return ruta, expandidos

        # Expandir sucesores
        for vecino, costo_paso in mapa.vecinos(*actual):
            if vecino in bloqueadas or vecino in cerrada:
                continue
            nuevo_g = g_actual + costo_paso
            if costo_extra is not None:
                nuevo_g += costo_extra(vecino)
            if nuevo_g < g.get(vecino, float('inf')):
                g[vecino] = nuevo_g
                padre[vecino] = actual
                contador += 1
                heapq.heappush(abierta, (nuevo_g + heuristica(vecino, salidas),
                                         nuevo_g, contador, vecino))

    return None, expandidos   # no hay salida alcanzable
