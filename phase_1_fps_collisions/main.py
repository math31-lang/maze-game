"""
MAZE GAME - Phase 1 : FPS Movement + Collisions
Lancer : python main.py
Contrôles : ZQSD / Flèches = bouger | Souris = regarder | Espace = sauter | Échap = quitter
"""

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

app = Ursina()

# ---------- CONFIG ----------
PLAYER_SPEED = 12
PLAYER_JUMP_HEIGHT = 2
PLAYER_GRAVITY = 1
MOUSE_SENSITIVITY = (80, 80)
WALL_HEIGHT = 3
WALL_THICKNESS = 1
MAZE_SIZE = 10  # 10x10 cases

# ---------- ENVIRONNEMENT ----------
# Sol
ground = Entity(
    model='plane',
    scale=(MAZE_SIZE * 2, 1, MAZE_SIZE * 2),
    color=color.rgb(40, 40, 40),
    texture='white_cube',
    collider='box'
)

# Plafond (visuel uniquement, SANS collider)
ceiling = Entity(
    model='plane',
    scale=(MAZE_SIZE * 2, 1, MAZE_SIZE * 2),
    y=WALL_HEIGHT,
    rotation_x=180,
    color=color.rgb(20, 20, 30),
    texture='white_cube'
    # collider='box'  ← SUPPRIMÉ : empêchait le joueur de bouger (écrasé entre sol et plafond)
)

# Murs extérieurs (boundary)
def create_boundary_walls():
    # Mur Nord
    Entity(model='cube', scale=(MAZE_SIZE * 2, WALL_HEIGHT, WALL_THICKNESS),
           position=(0, WALL_HEIGHT/2, MAZE_SIZE), color=color.rgb(80, 80, 80), collider='box')
    # Mur Sud
    Entity(model='cube', scale=(MAZE_SIZE * 2, WALL_HEIGHT, WALL_THICKNESS),
           position=(0, WALL_HEIGHT/2, -MAZE_SIZE), color=color.rgb(80, 80, 80), collider='box')
    # Mur Est
    Entity(model='cube', scale=(WALL_THICKNESS, WALL_HEIGHT, MAZE_SIZE * 2),
           position=(MAZE_SIZE, WALL_HEIGHT/2, 0), color=color.rgb(80, 80, 80), collider='box')
    # Mur Ouest
    Entity(model='cube', scale=(WALL_THICKNESS, WALL_HEIGHT, MAZE_SIZE * 2),
           position=(-MAZE_SIZE, WALL_HEIGHT/2, 0), color=color.rgb(80, 80, 80), collider='box')

create_boundary_walls()

# ---------- LABYRINTHE SIMPLE (murs intérieurs) ----------
# Layout : 1 = mur, 0 = vide
# Coordonnées : x = gauche/droite, z = avant/arrière (centré sur 0,0)
maze_layout = [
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

CELL_SIZE = 2  # Taille d'une case (mètres)

def build_maze_from_layout():
    for gz, row in enumerate(maze_layout):
        for gx, cell in enumerate(row):
            if cell == 1:
                # Convertir grille -> position monde (centré sur 0,0)
                world_x = (gx - len(row)/2 + 0.5) * CELL_SIZE
                world_z = (gz - len(maze_layout)/2 + 0.5) * CELL_SIZE
                Entity(
                    model='cube',
                    scale=(CELL_SIZE, WALL_HEIGHT, CELL_SIZE),
                    position=(world_x, WALL_HEIGHT/2, world_z),
                    color=color.rgb(100, 100, 100),
                    collider='box',
                    texture='white_cube'
                )

build_maze_from_layout()

# ---------- JOUEUR ----------
# Spawn dans une case vide connue : grille (1,1) = maze_layout[1][1] = 0
# Conversion grille -> monde : (gx - 5 + 0.5) * 2
spawn_gx, spawn_gz = 1, 1
spawn_x = (spawn_gx - 5 + 0.5) * CELL_SIZE
spawn_z = (spawn_gz - 5 + 0.5) * CELL_SIZE

player = FirstPersonController(
    speed=PLAYER_SPEED,
    jump_height=PLAYER_JUMP_HEIGHT,
    gravity=PLAYER_GRAVITY,
    mouse_sensitivity=MOUSE_SENSITIVITY,
    position=(spawn_x, 1.5, spawn_z),  # Dans le couloir (1,1)
    collider='capsule'
)

# Désactiver le curseur souris (mode FPS)
mouse.locked = True
mouse.visible = False

# ---------- UI MINIMALE ----------
# Crosshair simple
crosshair = Entity(
    parent=camera.ui,
    model='quad',
    color=color.white,
    scale=0.008,
    rotation_z=45
)
crosshair2 = Entity(
    parent=camera.ui,
    model='quad',
    color=color.white,
    scale=0.008,
    rotation_z=-45
)

# Texte debug position
debug_text = Text(
    text='',
    position=(-0.85, 0.45),
    origin=(-0.5, 0),
    scale=1.2,
    color=color.white,
    background=True
)

# ---------- LUMIÈRE ----------
DirectionalLight(y=10, z=5, rotation=(45, -45, 0), shadows=True)
AmbientLight(color=color.rgb(100, 100, 100))

# ---------- UPDATE ----------
def update():
    # Debug position
    debug_text.text = f'Pos: {player.position.x:.1f}, {player.position.y:.1f}, {player.position.z:.1f}\nSpeed: {PLAYER_SPEED}\nCells: {CELL_SIZE}x{CELL_SIZE}'
    
    # Échap pour quitter / déverrouiller souris
    if held_keys['escape']:
        application.quit()

def input(key):
    if key == 'escape':
        mouse.locked = not mouse.locked
        mouse.visible = not mouse.visible

# ---------- LANCER ----------
if __name__ == '__main__':
    print("=== MAZE GAME - Phase 1 ===")
    print("Contrôles : ZQSD / Flèches = bouger | Souris = regarder | Espace = sauter | Échap = menu/quitter")
    print("=============================")
    app.run()