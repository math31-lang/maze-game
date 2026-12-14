"""
CONFIG — Constantes centralisées du jeu
Source de vérité unique pour toutes les valeurs partagées.
"""
from ursina import color

# --- Joueur ---
PLAYER_SPEED = 12
PLAYER_JUMP_HEIGHT = 2
PLAYER_GRAVITY = 1
MOUSE_SENSITIVITY = (80, 80)

# --- Labyrinthe ---
CELL_SIZE = 2           # Taille d'une case (mètres)
WALL_HEIGHT = 3
WALL_THICKNESS = 1
MAZE_SIZE = 10          # Grille 10x10

# Layout : 1 = mur, 0 = couloir
MAZE_LAYOUT = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 0, 1, 0, 1],
    [1, 1, 1, 1, 0, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]

# --- Zones & Codes ---
ZONE_CODES = {
    "zone_1": "7241",
    "zone_2": "3590",  # non utilisé (zone 2 = trigger direct)
}
ZONE_ORDER = ["zone_1", "zone_2"]

# --- Couleurs ---
COLORS = {
    "floor": color.rgb(40, 40, 40),
    "wall": color.rgb(100, 100, 100),
    "wall_dark": color.rgb(80, 80, 80),
    "ceiling": color.rgb(20, 20, 30),
    "clue": color.rgb(255, 200, 50),   # jaune/or pour indices
    "door": color.rgb(180, 120, 40),   # marron porte
    "keypad_bg": color.rgb(20, 20, 30),
    "keypad_btn": color.rgb(60, 60, 80),
    "keypad_btn_hover": color.rgb(100, 100, 140),
    "keypad_btn_press": color.rgb(150, 150, 180),
    "success": color.rgb(50, 255, 100),
    "error": color.rgb(255, 80, 80),
}

# --- Keypad ---
CODE_LENGTH = 4
KEYPAD_SCALE = 0.6