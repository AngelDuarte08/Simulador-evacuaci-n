"""
mapa.py
-------
Representa el edificio como una cuadrícula (grid) de celdas.

Cada carácter del plano significa:
    '#'  muro (no se puede atravesar)
    'M'  mueble / obstáculo (no se puede atravesar)
    '.'  piso libre
    'E'  salida de emergencia

El plano es un piso de oficinas con 8 salones, un pasillo central
y 4 salidas (izquierda, derecha, arriba y abajo).
"""

import math

PLANO = [
    "####################EE######################",
    "#..........#..........#.........#..........#",
    "#..........#..........#.........#..MM......#",
    "#..MMM.....#..MMMM....#.........#..MM......#",
    "#..MMM........MMMM....#.........#..MM......#",
    "#..........#..........#............MM......#",
    "#..........#..........#..MMMM...#..MM......#",
    "#..........#..........#..MMMM...#..........#",
    "#..........#..........#.........#..........#",
    "#..........#..........#.........#..........#",
    "#####..#########..#########..########..#####",
    "#..........................................#",
    "#..........................................#",
    "E.......MM.................................E",
    "E.............................MMM..........E",
    "#..........................................#",
    "#..........................................#",
    "#####..#########..#########..########..#####",
    "#..........#..........#.........#..........#",
    "#..........#..........#.........#..........#",
    "#..........#..MM..MM..#.........#..........#",
    "#..MMMM....#..MM..MM..#..MMMMM..#..........#",
    "#..MMMM....#..MM..MM.....MMMMM..#..........#",
    "#..........#..MM..MM..#.........#...MMMM...#",
    "#..........#..........#.........#...MMMM...#",
    "#..........#..........#.........#..........#",
    "#..........#..........#.........#..........#",
    "##################################EE########",
]

# Movimientos posibles: 8 direcciones (vecindad de Moore)
DIRECCIONES = [(1, 0), (-1, 0), (0, 1), (0, -1),
               (1, 1), (1, -1), (-1, 1), (-1, -1)]


class Mapa:
    def __init__(self, plano=PLANO):
        self.alto = len(plano)
        self.ancho = len(plano[0])
        # Copia editable del plano (el usuario puede poner/quitar muros)
        self.celdas = [list(fila) for fila in plano]
        self.salidas = [(x, y) for y in range(self.alto)
                        for x in range(self.ancho) if self.celdas[y][x] == 'E']

    # ------------------------------------------------------------------
    def dentro(self, x, y):
        return 0 <= x < self.ancho and 0 <= y < self.alto

    def es_transitable(self, x, y):
        """Una celda es transitable si es piso o salida."""
        return self.dentro(x, y) and self.celdas[y][x] in ('.', 'E')

    def es_salida(self, x, y):
        return self.celdas[y][x] == 'E'

    def celdas_libres(self):
        return [(x, y) for y in range(self.alto) for x in range(self.ancho)
                if self.celdas[y][x] == '.']

    def alternar_muro(self, x, y):
        """Permite al usuario agregar o quitar obstáculos con el mouse."""
        if not self.dentro(x, y):
            return
        if self.celdas[y][x] == '.':
            self.celdas[y][x] = 'M'
        elif self.celdas[y][x] == 'M':
            self.celdas[y][x] = '.'

    # ------------------------------------------------------------------
    def vecinos(self, x, y):
        """
        Devuelve las celdas vecinas transitables y el costo de moverse:
        1 en línea recta y sqrt(2) en diagonal.
        No se permite 'cortar esquinas' entre dos muros en diagonal.
        """
        for dx, dy in DIRECCIONES:
            nx, ny = x + dx, y + dy
            if not self.es_transitable(nx, ny):
                continue
            if dx != 0 and dy != 0:
                if not (self.es_transitable(x + dx, y) and self.es_transitable(x, y + dy)):
                    continue
                yield (nx, ny), math.sqrt(2)
            else:
                yield (nx, ny), 1.0
