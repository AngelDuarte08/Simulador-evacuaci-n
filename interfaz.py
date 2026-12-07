"""
interfaz.py
-----------
Todo lo que se dibuja en la ventana (pygame):
  * el edificio (pisos, muros, muebles, salidas),
  * el fuego y el humo,
  * las personas y, opcionalmente, sus rutas planeadas con A*,
  * el panel lateral con estadísticas, gráfica y botones.
"""

import math
import random

import pygame

import config as C
from agente import EVACUANDO, VICTIMA, MODO_ASTAR

T = C.TAM_CELDA


def fuente(tam, negrita=False):
    return pygame.font.SysFont("helveticaneue,helvetica,arial", tam, bold=negrita)


class Boton:
    def __init__(self, rect, texto, accion):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.accion = accion

    def dibujar(self, sup, f, mouse):
        color = C.C_BOTON_HOVER if self.rect.collidepoint(mouse) else C.C_BOTON
        pygame.draw.rect(sup, color, self.rect, border_radius=8)
        txt = f.render(self.texto, True, C.C_TEXTO)
        sup.blit(txt, txt.get_rect(center=self.rect.center))


class Interfaz:
    def __init__(self, sim):
        self.sim = sim
        self.ancho_mapa = sim.mapa.ancho * T
        self.alto_mapa = sim.mapa.alto * T
        self.ancho = self.ancho_mapa + C.ANCHO_PANEL
        self.alto = self.alto_mapa
        self.f_titulo = fuente(22, True)
        self.f_sub = fuente(13)
        self.f_dato = fuente(20, True)
        self.f_etq = fuente(12)
        self.f_boton = fuente(14, True)
        self.f_salida = fuente(10, True)
        self.f_banner = fuente(26, True)
        self.mostrar_rutas = True
        self.fondo = None
        self.reconstruir_fondo()

    # ==================================================================
    # Mapa estático (se pre-dibuja una vez para que sea rápido)
    # ==================================================================
    def reconstruir_fondo(self):
        m = self.sim.mapa
        sup = pygame.Surface((self.ancho_mapa, self.alto_mapa))
        for y in range(m.alto):
            for x in range(m.ancho):
                r = pygame.Rect(x * T, y * T, T, T)
                c = m.celdas[y][x]
                if c == '#':
                    pygame.draw.rect(sup, C.C_MURO, r)
                elif c == 'E':
                    pygame.draw.rect(sup, C.C_SALIDA, r)
                else:
                    pygame.draw.rect(sup, C.C_PISO if (x + y) % 2 else C.C_PISO_ALT, r)
                    if c == 'M':
                        pygame.draw.rect(sup, C.C_MUEBLE, r.inflate(-3, -3), border_radius=3)
        # Letrero "SALIDA" junto a cada salida
        etiquetadas = set()
        for (x, y) in m.salidas:
            if any(abs(x - ex) + abs(y - ey) <= 2 for ex, ey in etiquetadas):
                continue
            etiquetadas.add((x, y))
            txt = self.f_salida.render("SALIDA", True, (255, 255, 255))
            if x == 0 or x == m.ancho - 1:
                txt = pygame.transform.rotate(txt, 90)
                sup.blit(txt, txt.get_rect(center=(x * T + T // 2, y * T + T)))
            else:
                sup.blit(txt, txt.get_rect(center=(x * T + T, y * T + T // 2)))
        self.fondo = sup

    # ==================================================================
    def dibujar(self, pantalla, alfa, corriendo, velocidad, mouse):
        pantalla.fill(C.C_FONDO)
        pantalla.blit(self.fondo, (0, 0))
        self._dibujar_humo(pantalla)
        self._dibujar_fuego(pantalla)
        if self.mostrar_rutas and self.sim.modo == MODO_ASTAR:
            self._dibujar_rutas(pantalla)
        self._dibujar_personas(pantalla, alfa)
        if self.sim.terminada:
            self._dibujar_banner(pantalla)
        self._dibujar_panel(pantalla, corriendo, velocidad, mouse)

    def _dibujar_humo(self, pantalla):
        capa = pygame.Surface((self.ancho_mapa, self.alto_mapa), pygame.SRCALPHA)
        for (x, y), d in self.sim.fuego.peligro.items():
            if d > 0:
                a = int(130 * (1 - (d - 1) / C.RADIO_HUMO))
                capa.fill((*C.C_HUMO, a), (x * T, y * T, T, T))
        pantalla.blit(capa, (0, 0))

    def _dibujar_fuego(self, pantalla):
        t = pygame.time.get_ticks() // 120
        for (x, y) in self.sim.fuego.celdas:
            col = C.C_FUEGO[(x * 7 + y * 13 + t) % 3]
            r = pygame.Rect(x * T, y * T, T, T)
            pygame.draw.rect(pantalla, col, r)
            pygame.draw.circle(pantalla, (255, 210, 80), r.center, T // 4 + (x + y + t) % 3)

    def _dibujar_rutas(self, pantalla):
        capa = pygame.Surface((self.ancho_mapa, self.alto_mapa), pygame.SRCALPHA)
        for a in self.sim.agentes:
            if a.estado != EVACUANDO or len(a.ruta) < 1:
                continue
            puntos = [a.pos] + a.ruta
            pts = [(x * T + T // 2, y * T + T // 2) for x, y in puntos]
            if len(pts) > 1:
                pygame.draw.lines(capa, (*C.C_RUTA, 55), False, pts, 2)
        pantalla.blit(capa, (0, 0))

    def _dibujar_personas(self, pantalla, alfa):
        sim = self.sim
        rad = T // 2 - 3
        for a in sim.agentes:
            if a.estado == VICTIMA:
                cx, cy = a.pos[0] * T + T // 2, a.pos[1] * T + T // 2
                pygame.draw.line(pantalla, C.C_VICTIMA, (cx - 5, cy - 5), (cx + 5, cy + 5), 3)
                pygame.draw.line(pantalla, C.C_VICTIMA, (cx - 5, cy + 5), (cx + 5, cy - 5), 3)
                continue
            if a.estado != EVACUANDO:
                continue
            # Interpolación entre la posición anterior y la actual -> movimiento suave
            x = a.pos_anterior[0] + (a.pos[0] - a.pos_anterior[0]) * alfa
            y = a.pos_anterior[1] + (a.pos[1] - a.pos_anterior[1]) * alfa
            centro = (int(x * T + T // 2), int(y * T + T // 2))
            if sim.tick < a.reaccion:
                color = (160, 175, 200)          # aún no reacciona
            elif sim.fuego.hay_humo(a.pos):
                color = C.C_PERSONA_HUMO         # en humo (más lento)
            else:
                color = C.C_PERSONA
            pygame.draw.circle(pantalla, (255, 255, 255), centro, rad + 1)
            pygame.draw.circle(pantalla, color, centro, rad)

    def _dibujar_banner(self, pantalla):
        s = self.sim
        r = pygame.Rect(0, 0, 560, 96)
        r.center = (self.ancho_mapa // 2, self.alto_mapa // 2)
        caja = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(caja, (20, 22, 30, 225), caja.get_rect(), border_radius=14)
        pantalla.blit(caja, r)
        t1 = self.f_banner.render(f"Evacuación terminada: {s.porcentaje_exito:.0f}% a salvo", True, C.C_TEXTO)
        t2 = self.f_sub.render(f"{s.a_salvo} a salvo · {s.victimas} víctimas · {s.en_edificio} atrapados · "
                               f"{s.segundos:.1f} s   —   R: nuevo escenario   M: cambiar agente",
                               True, C.C_TEXTO_SUAVE)
        pantalla.blit(t1, t1.get_rect(center=(r.centerx, r.y + 36)))
        pantalla.blit(t2, t2.get_rect(center=(r.centerx, r.y + 70)))

    # ==================================================================
    # Panel lateral
    # ==================================================================
    def crear_botones(self, acciones):
        x0 = self.ancho_mapa + 18
        w = (C.ANCHO_PANEL - 36 - 8) // 2
        filas = [
            [("Iniciar / Pausar", "pausa"), ("Un paso", "paso")],
            [("Reiniciar (R)", "reiniciar"), ("Cambiar agente (M)", "modo")],
            [("Rutas A* (P)", "rutas"), ("Velocidad +/-", "velocidad")],
        ]
        self.botones = []
        y = 420
        for fila in filas:
            for i, (texto, clave) in enumerate(fila):
                self.botones.append(Boton((x0 + i * (w + 8), y, w, 34), texto, acciones[clave]))
            y += 42

    def _dibujar_panel(self, pantalla, corriendo, velocidad, mouse):
        s = self.sim
        x0 = self.ancho_mapa
        pygame.draw.rect(pantalla, C.C_PANEL, (x0, 0, C.ANCHO_PANEL, self.alto))
        x = x0 + 18
        y = 14
        pantalla.blit(self.f_titulo.render("Simulación de evacuación", True, C.C_TEXTO), (x, y))
        y += 28
        pantalla.blit(self.f_sub.render("Fundamentos de Inteligencia Artificial", True, C.C_TEXTO_SUAVE), (x, y))
        y += 26

        # Modo del agente
        es_astar = s.modo == MODO_ASTAR
        etiqueta = "Agente: A* (búsqueda informada)" if es_astar else "Agente: reactivo simple"
        col = C.C_ACENTO if es_astar else C.C_AMARILLO
        r = pygame.Rect(x, y, C.ANCHO_PANEL - 36, 28)
        pygame.draw.rect(pantalla, col, r, 2, border_radius=14)
        t = self.f_boton.render(etiqueta, True, col)
        pantalla.blit(t, t.get_rect(center=r.center))
        y += 40

        estado = "TERMINADA" if s.terminada else ("CORRIENDO" if corriendo else "EN PAUSA")
        col_est = C.C_VERDE if corriendo and not s.terminada else C.C_TEXTO_SUAVE
        pantalla.blit(self.f_etq.render(f"{estado}   ·   velocidad x{velocidad}", True, col_est), (x, y))
        y += 22

        # Tarjetas de datos (2 columnas)
        datos = [
            ("Tiempo", f"{s.segundos:.1f} s", C.C_TEXTO),
            ("Dentro", f"{s.en_edificio}", C.C_AMARILLO),
            ("A salvo", f"{s.a_salvo}", C.C_VERDE),
            ("Víctimas", f"{s.victimas}", C.C_ROJO),
            ("Éxito", f"{s.porcentaje_exito:.0f}%", C.C_TEXTO),
            ("T. prom. salida", f"{s.tiempo_promedio:.1f} s", C.C_TEXTO),
            ("Búsquedas A*", f"{s.busquedas}", C.C_TEXTO_SUAVE),
            ("Nodos expandidos", f"{s.nodos_expandidos:,}", C.C_TEXTO_SUAVE),
        ]
        w = (C.ANCHO_PANEL - 36 - 8) // 2
        for i, (etq, val, colv) in enumerate(datos):
            cx = x + (i % 2) * (w + 8)
            cy = y + (i // 2) * 50
            pygame.draw.rect(pantalla, C.C_FONDO, (cx, cy, w, 44), border_radius=8)
            pantalla.blit(self.f_etq.render(etq, True, C.C_TEXTO_SUAVE), (cx + 10, cy + 5))
            pantalla.blit(self.f_dato.render(val, True, colv), (cx + 10, cy + 19))
        y += 4 * 50 + 4

        # Gráfica: personas a salvo / víctimas en el tiempo
        self._dibujar_grafica(pantalla, pygame.Rect(x, y, C.ANCHO_PANEL - 36, 0 + 74))

        for b in self.botones:
            b.dibujar(pantalla, self.f_etq, mouse)

        # Leyenda y controles
        y = 552
        leyenda = [((C.C_PERSONA), "Persona evacuando"), ((160, 175, 200), "Aún no reacciona"),
                   (C.C_PERSONA_HUMO, "En humo (más lenta)"), (C.C_FUEGO[0], "Fuego"),
                   (C.C_SALIDA, "Salida"), (C.C_MUEBLE, "Mueble / obstáculo")]
        for i, (col, txt) in enumerate(leyenda):
            cx = x + (i % 2) * (w + 8)
            cy = y + (i // 2) * 20
            pygame.draw.circle(pantalla, col, (cx + 6, cy + 8), 6)
            pantalla.blit(self.f_etq.render(txt, True, C.C_TEXTO_SUAVE), (cx + 18, cy + 1))
        y += 66
        for linea in ("Clic izq.: iniciar fuego   ·   Clic der.: poner/quitar obstáculo",
                      "Espacio: pausa  ·  Flechas arriba/abajo: personas (" + str(s.num_personas) + ")  ·  S: captura"):
            pantalla.blit(self.f_etq.render(linea, True, C.C_TEXTO_SUAVE), (x, y))
            y += 17

    def _dibujar_grafica(self, pantalla, r):
        s = self.sim
        pygame.draw.rect(pantalla, C.C_FONDO, r, border_radius=8)
        total = max(1, len(s.agentes))
        hist = s.historial
        max_t = max(60, hist[-1][0])
        def punto(t, v):
            return (r.x + 8 + (r.w - 16) * t / max_t, r.bottom - 8 - (r.h - 22) * v / total)
        for idx, col in ((1, C.C_VERDE), (2, C.C_ROJO)):
            pts = [punto(h[0], h[idx]) for h in hist[:: max(1, len(hist) // 200)]] + [punto(hist[-1][0], hist[-1][idx])]
            if len(pts) > 1:
                pygame.draw.lines(pantalla, col, False, pts, 2)
        pantalla.blit(self.f_etq.render("a salvo / víctimas vs. tiempo", True, C.C_TEXTO_SUAVE), (r.x + 8, r.y + 4))
