"""
fuego.py
--------
Modelo del incendio como un AUTÓMATA CELULAR estocástico.

Regla de transición (en cada tick):
    Una celda de piso se incendia con probabilidad p por cada
    vecina (4 direcciones) que ya esté en llamas.

Además se calcula un "mapa de peligro": la distancia de cada celda al
fuego (BFS multi-origen). Las celdas a menos de RADIO_HUMO se
consideran con humo: los agentes se mueven más lento ahí y A* las
penaliza para evitarlas.
"""

import random
from collections import deque

import config

VECINOS_4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]


class Fuego:
    def __init__(self, mapa):
        self.mapa = mapa
        self.celdas = set()        # celdas en llamas
        self.peligro = {}          # celda -> distancia al fuego (<= RADIO_HUMO)

    def encender(self, x, y):
        if self.mapa.dentro(x, y) and self.mapa.celdas[y][x] == '.':
            self.celdas.add((x, y))
            self.actualizar_peligro()

    def propagar(self):
        """Aplica la regla del autómata celular una vez."""
        nuevas = set()
        for (x, y) in self.celdas:
            for dx, dy in VECINOS_4:
                nx, ny = x + dx, y + dy
                if (nx, ny) in self.celdas:
                    continue
                # El fuego no atraviesa muros ni llega a las salidas
                if self.mapa.dentro(nx, ny) and self.mapa.celdas[ny][nx] in ('.', 'M'):
                    if random.random() < config.PROB_PROPAGACION:
                        nuevas.add((nx, ny))
        if nuevas:
            self.celdas |= nuevas
            self.actualizar_peligro()
        return nuevas

    def actualizar_peligro(self):
        """BFS desde todas las celdas en llamas hasta RADIO_HUMO."""
        self.peligro = {c: 0 for c in self.celdas}
        cola = deque(self.celdas)
        while cola:
            x, y = cola.popleft()
            d = self.peligro[(x, y)]
            if d >= config.RADIO_HUMO:
                continue
            for dx, dy in VECINOS_4:
                v = (x + dx, y + dy)
                if v not in self.peligro and self.mapa.es_transitable(*v):
                    self.peligro[v] = d + 1
                    cola.append(v)

    def costo_peligro(self, celda):
        """Penalización que usa A*: mayor mientras más cerca del fuego."""
        d = self.peligro.get(celda)
        if d is None or d == 0:
            return 0.0
        return config.PENALIZACION_PELIGRO / d

    def hay_humo(self, celda):
        d = self.peligro.get(celda)
        return d is not None and d > 0
