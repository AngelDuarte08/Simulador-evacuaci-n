"""
simulacion.py
-------------
Motor de la simulación: une el mapa, el fuego y los agentes y avanza
el mundo en pasos discretos de tiempo (ticks).

Orden de cada tick:
    1. El fuego se propaga (autómata celular).
    2. Las personas atrapadas por el fuego se marcan como víctimas.
    3. Cada persona (en orden aleatorio para ser justos) decide y actúa.
    4. Se actualizan las estadísticas.
"""

import random

import config
from agente import Agente, A_SALVO, EVACUANDO, VICTIMA, MODO_ASTAR
from fuego import Fuego
from mapa import Mapa


class Simulacion:
    def __init__(self, num_personas=config.NUM_PERSONAS, modo=MODO_ASTAR, semilla=None):
        self.num_personas = num_personas
        self.modo = modo
        self.reiniciar(semilla)

    # ------------------------------------------------------------------
    def reiniciar(self, semilla=None, conservar_mapa=False):
        if semilla is not None:
            random.seed(semilla)
        if not conservar_mapa or not hasattr(self, "mapa"):
            self.mapa = Mapa()
        self.fuego = Fuego(self.mapa)
        self.tick = 0
        self.terminada = False
        self.nodos_expandidos = 0
        self.busquedas = 0
        self.historial = [(0, 0, 0)]     # (tick, a salvo, víctimas)

        libres = self.mapa.celdas_libres()
        random.shuffle(libres)

        # Origen del fuego: lejos de las salidas para que sea interesante
        candidatos = [c for c in libres
                      if min(abs(c[0] - s[0]) + abs(c[1] - s[1]) for s in self.mapa.salidas) > 10]
        self.origen_fuego = random.choice(candidatos)

        # Las personas aparecen en celdas libres que no estén junto al fuego
        posiciones = [c for c in libres
                      if abs(c[0] - self.origen_fuego[0]) + abs(c[1] - self.origen_fuego[1]) > 3]
        self.agentes = [Agente(i, posiciones[i]) for i in range(min(self.num_personas, len(posiciones)))]
        self.ocupadas = {a.pos: a for a in self.agentes}

    # ------------------------------------------------------------------
    def paso(self):
        """Avanza la simulación un tick."""
        if self.terminada:
            return
        self.tick += 1

        # 1) Fuego
        if self.tick == config.TICKS_SIN_FUEGO + 1:
            self.fuego.encender(*self.origen_fuego)
        else:
            self.fuego.propagar()

        activos = [a for a in self.agentes if a.estado == EVACUANDO]
        for a in activos:
            a.pos_anterior = a.pos

        # 2) Víctimas
        for a in activos:
            if a.pos in self.fuego.celdas:
                a.estado = VICTIMA
                self.ocupadas.pop(a.pos, None)

        # 3) Percibir - decidir - actuar
        activos = [a for a in activos if a.estado == EVACUANDO]
        random.shuffle(activos)
        for a in activos:
            if self.tick < a.reaccion:   # todavía no reacciona a la alarma
                continue
            factor = 0.5 if self.fuego.hay_humo(a.pos) else 1.0   # el humo frena
            a.avance += a.velocidad * factor
            if a.avance < 1.0:
                continue
            a.avance -= 1.0

            destino = a.decidir(self)
            if destino is None:
                a.espera += 1
                continue
            if destino in self.ocupadas or destino in self.fuego.celdas:
                a.espera += 1           # celda ocupada: esperar
                continue

            del self.ocupadas[a.pos]
            a.mover_a(destino)
            if self.mapa.es_salida(*destino):
                a.estado = A_SALVO
                a.tiempo_salida = self.tick
            else:
                self.ocupadas[destino] = a

        # 4) Estadísticas
        self.historial.append((self.tick, self.a_salvo, self.victimas))
        if self.en_edificio == 0 or self.segundos >= config.TIEMPO_MAX:
            self.terminada = True

    # ------------------------------------------------------------------
    # Propiedades para mostrar en el panel
    @property
    def a_salvo(self):
        return sum(1 for a in self.agentes if a.estado == A_SALVO)

    @property
    def victimas(self):
        return sum(1 for a in self.agentes if a.estado == VICTIMA)

    @property
    def en_edificio(self):
        return sum(1 for a in self.agentes if a.estado == EVACUANDO)

    @property
    def segundos(self):
        return self.tick * config.SEGUNDOS_POR_TICK

    @property
    def tiempo_promedio(self):
        t = [a.tiempo_salida for a in self.agentes if a.tiempo_salida is not None]
        return (sum(t) / len(t)) * config.SEGUNDOS_POR_TICK if t else 0.0

    @property
    def porcentaje_exito(self):
        return 100.0 * self.a_salvo / max(1, len(self.agentes))
