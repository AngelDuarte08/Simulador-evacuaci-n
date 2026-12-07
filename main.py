"""
main.py
-------
Punto de entrada. Abre la ventana y ejecuta el ciclo principal:

    while True:
        1. leer eventos (teclado / mouse / botones)
        2. avanzar la simulación según la velocidad elegida
        3. dibujar

Uso:
    python main.py                       # abre la ventana
    python main.py --captura img.png     # guarda una imagen sin abrir ventana
"""

import argparse
import os
import random
import sys

import config as C
from agente import MODO_ASTAR, MODO_REACTIVO
from simulacion import Simulacion

VELOCIDADES = [1, 2, 4, 8]


class App:
    def __init__(self, modo=MODO_ASTAR, semilla=None):
        import pygame
        from interfaz import Interfaz
        self.pg = pygame
        pygame.init()
        self.semilla = semilla if semilla is not None else random.randint(0, 99999)
        self.sim = Simulacion(modo=modo, semilla=self.semilla)
        self.ui = Interfaz(self.sim)
        self.corriendo = False
        self.i_vel = 0
        self.acumulado = 0.0
        self.ui.crear_botones({
            "pausa": self.alternar_pausa,
            "paso": self.un_paso,
            "reiniciar": self.nuevo_escenario,
            "modo": self.cambiar_modo,
            "rutas": self.alternar_rutas,
            "velocidad": self.cambiar_velocidad,
        })

    # --------------------------- acciones -----------------------------
    def alternar_pausa(self):
        if self.sim.terminada:
            self.reiniciar_mismo()
        self.corriendo = not self.corriendo

    def un_paso(self):
        self.corriendo = False
        self.sim.paso()
        self.acumulado = 0.999

    def nuevo_escenario(self):
        """Escenario nuevo: otra distribución de personas y otro origen del fuego."""
        self.semilla = random.randint(0, 99999)
        self.sim.reiniciar(self.semilla)
        self.ui.reconstruir_fondo()
        self.corriendo = False

    def reiniciar_mismo(self):
        """Mismo escenario (misma semilla y mismo mapa) para comparar agentes."""
        self.sim.reiniciar(self.semilla, conservar_mapa=True)
        self.corriendo = False

    def cambiar_modo(self):
        self.sim.modo = MODO_REACTIVO if self.sim.modo == MODO_ASTAR else MODO_ASTAR
        self.reiniciar_mismo()

    def alternar_rutas(self):
        self.ui.mostrar_rutas = not self.ui.mostrar_rutas

    def cambiar_velocidad(self, delta=1):
        self.i_vel = (self.i_vel + delta) % len(VELOCIDADES)

    # --------------------------- eventos ------------------------------
    def celda_bajo_mouse(self, pos):
        x, y = pos[0] // C.TAM_CELDA, pos[1] // C.TAM_CELDA
        return (x, y) if self.sim.mapa.dentro(x, y) else None

    def manejar_eventos(self):
        pg = self.pg
        for ev in pg.event.get():
            if ev.type == pg.QUIT:
                return False
            if ev.type == pg.KEYDOWN:
                if ev.key == pg.K_ESCAPE:
                    return False
                elif ev.key == pg.K_SPACE:
                    self.alternar_pausa()
                elif ev.key == pg.K_r:
                    self.nuevo_escenario()
                elif ev.key == pg.K_m:
                    self.cambiar_modo()
                elif ev.key == pg.K_p:
                    self.alternar_rutas()
                elif ev.key in (pg.K_n, pg.K_RIGHT):
                    self.un_paso()
                elif ev.key in (pg.K_PLUS, pg.K_EQUALS, pg.K_KP_PLUS):
                    self.i_vel = min(self.i_vel + 1, len(VELOCIDADES) - 1)
                elif ev.key in (pg.K_MINUS, pg.K_KP_MINUS):
                    self.i_vel = max(self.i_vel - 1, 0)
                elif ev.key == pg.K_UP:
                    self.sim.num_personas = min(self.sim.num_personas + 10, 400)
                    self.reiniciar_mismo()
                elif ev.key == pg.K_DOWN:
                    self.sim.num_personas = max(self.sim.num_personas - 10, 10)
                    self.reiniciar_mismo()
                elif ev.key == pg.K_s:
                    nombre = f"captura_{self.sim.tick}.png"
                    pg.image.save(self.pantalla, nombre)
                    print("Captura guardada:", nombre)
            if ev.type == pg.MOUSEBUTTONDOWN:
                for b in self.ui.botones:
                    if b.rect.collidepoint(ev.pos):
                        b.accion()
                        break
                else:
                    celda = self.celda_bajo_mouse(ev.pos)
                    if celda and ev.pos[0] < self.ui.ancho_mapa:
                        if ev.button == 1:
                            self.sim.fuego.encender(*celda)
                        elif ev.button == 3 and celda not in self.sim.ocupadas:
                            self.sim.mapa.alternar_muro(*celda)
                            self.ui.reconstruir_fondo()
        return True

    # ------------------------- ciclo principal ------------------------
    def ejecutar(self):
        pg = self.pg
        self.pantalla = pg.display.set_mode((self.ui.ancho, self.ui.alto))
        pg.display.set_caption("Simulación de evacuación - Fundamentos de IA")
        reloj = pg.time.Clock()
        while self.manejar_eventos():
            dt = reloj.tick(C.FPS) / 1000.0
            if self.corriendo and not self.sim.terminada:
                self.acumulado += dt * C.TICKS_POR_SEGUNDO * VELOCIDADES[self.i_vel]
                while self.acumulado >= 1.0 and not self.sim.terminada:
                    self.sim.paso()
                    self.acumulado -= 1.0
            alfa = min(self.acumulado, 1.0) if self.corriendo else 1.0
            self.ui.dibujar(self.pantalla, alfa, self.corriendo, VELOCIDADES[self.i_vel],
                            pg.mouse.get_pos())
            pg.display.flip()
        pg.quit()


def captura(ruta, modo, ticks, semilla):
    """Genera una imagen de la simulación sin abrir ventana (para la presentación)."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    app = App(modo=modo, semilla=semilla)
    pg = app.pg
    pantalla = pg.display.set_mode((app.ui.ancho, app.ui.alto))
    for _ in range(ticks):
        app.sim.paso()
    app.ui.dibujar(pantalla, 1.0, ticks > 0, 1, (-1, -1))
    pg.image.save(pantalla, ruta)
    print(f"{ruta}: tick {app.sim.tick}, a salvo {app.sim.a_salvo}, víctimas {app.sim.victimas}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Simulación de evacuación con agentes inteligentes")
    p.add_argument("--modo", choices=[MODO_ASTAR, MODO_REACTIVO], default=MODO_ASTAR)
    p.add_argument("--semilla", type=int, default=None)
    p.add_argument("--captura", help="guardar imagen PNG y salir")
    p.add_argument("--ticks", type=int, default=0, help="ticks a simular antes de la captura")
    a = p.parse_args()
    if a.captura:
        captura(a.captura, a.modo, a.ticks, a.semilla if a.semilla is not None else 7)
        sys.exit(0)
    App(modo=a.modo, semilla=a.semilla).ejecutar()
