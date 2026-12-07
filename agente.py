"""
agente.py
---------
Cada persona del edificio es un AGENTE que sigue el ciclo:

        PERCIBIR  ->  DECIDIR  ->  ACTUAR

  * Percibe: su posición, dónde está el fuego, el humo y si la
    siguiente celda está ocupada por otra persona.
  * Decide: qué celda tomar a continuación.
  * Actúa: se mueve (si la celda está libre) o espera.

Hay dos tipos de agente para poder compararlos:

  1. Agente basado en objetivos (A*): planifica la ruta completa a la
     salida más segura y la recalcula cuando el entorno cambia.
  2. Agente reactivo simple: sólo mira sus vecinos y da el paso que
     más lo acerca en línea recta a la salida (sin plan). Suele
     quedarse atorado detrás de muros, igual que una persona en pánico.
"""

import math
import random

import config
from busqueda import a_estrella

EVACUANDO = "evacuando"
A_SALVO = "a_salvo"
VICTIMA = "victima"

MODO_ASTAR = "A*"
MODO_REACTIVO = "Reactivo"


class Agente:
    def __init__(self, ident, pos):
        self.id = ident
        self.pos = pos
        self.pos_anterior = pos
        self.estado = EVACUANDO
        self.velocidad = random.uniform(0.55, 1.0)   # no todos caminan igual
        self.avance = random.random()                # desfase inicial
        # Tiempo (en ticks) que tarda en darse cuenta de la emergencia
        self.reaccion = int(random.uniform(0, config.REACCION_MAX) / config.SEGUNDOS_POR_TICK)
        self.ruta = []
        self.espera = 0
        self.ultimo_plan = -999
        self.tiempo_salida = None
        self.pasos = 0

    # ==================================================================
    # PERCIBIR + DECIDIR
    # ==================================================================
    def decidir(self, sim):
        if sim.modo == MODO_ASTAR:
            return self._decidir_astar(sim)
        return self._decidir_reactivo(sim)

    # ---------------------- Agente con A* -----------------------------
    def _necesita_replanear(self, sim):
        if not self.ruta:
            return True
        if any(c in sim.fuego.celdas for c in self.ruta):   # ruta bloqueada por fuego
            return True
        if self.espera >= config.ESPERA_MAX:                # atorado en la multitud
            return True
        # Revisión periódica (escalonada por id para repartir el cómputo)
        return (sim.tick + self.id) % config.TICKS_REPLANEAR == 0

    def _decidir_astar(self, sim):
        if self._necesita_replanear(sim):
            evitar_gente = self.espera >= config.ESPERA_MAX

            def costo_extra(celda):
                c = sim.fuego.costo_peligro(celda)
                if evitar_gente and celda in sim.ocupadas:
                    c += config.PENALIZACION_OCUPADA
                return c

            ruta, expandidos = a_estrella(sim.mapa, self.pos, sim.mapa.salidas,
                                          bloqueadas=sim.fuego.celdas,
                                          costo_extra=costo_extra)
            sim.nodos_expandidos += expandidos
            sim.busquedas += 1
            self.ruta = ruta or []
            self.ultimo_plan = sim.tick
            if evitar_gente:
                self.espera = 0
        return self.ruta[0] if self.ruta else None

    # --------------------- Agente reactivo ----------------------------
    def _decidir_reactivo(self, sim):
        salidas = sim.mapa.salidas
        objetivo = min(salidas, key=lambda s: math.dist(s, self.pos))
        actual = math.dist(objetivo, self.pos)
        opciones = []
        for celda, _ in sim.mapa.vecinos(*self.pos):
            if celda in sim.fuego.celdas:
                continue
            opciones.append((math.dist(objetivo, celda), random.random(), celda))
        if not opciones:
            return None
        opciones.sort()
        mejor = opciones[0]
        # Si ningún vecino mejora (atorado tras un muro) se mueve al azar
        if mejor[0] >= actual and random.random() < 0.5:
            return random.choice(opciones)[2]
        return mejor[2]

    # ==================================================================
    # ACTUAR
    # ==================================================================
    def mover_a(self, celda):
        self.pos = celda
        self.pasos += 1
        if self.ruta and self.ruta[0] == celda:
            self.ruta.pop(0)
        else:
            self.ruta = []
        self.espera = 0
