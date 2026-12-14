"""
MAZE GAME — Phase 2 : Système de zones + Keypad
Lancer : python main.py
"""
from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

import config
from systems.zone_manager import ZoneManager
from ui.hud import init_hud, show_crosshair


app = Ursina(
    title='Maze Game - Phase 2',
    borderless=False,
    fullscreen=False,
    development_mode=True
)

# --- CONFIG URSANA ---
window.exit_button.visible = False
window.fps_counter.enabled = True

# --- HUD ---
init_hud()
show_crosshair()

# --- ZONE MANAGER (d'abord pour avoir la zone) ---
zone_manager = ZoneManager()

# Charger la première zone (zone_1) AVANT de créer le player
zone_manager.load_zone("zone_1")

# Attendre un frame que la zone soit construite, puis créer le player au bon spawn
def create_player_after_zone():
    if zone_manager.current_zone and hasattr(zone_manager.current_zone, 'get_spawn_position'):
        spawn_pos = zone_manager.current_zone.get_spawn_position()
        global player
        player = FirstPersonController(
            speed=config.PLAYER_SPEED,
            jump_height=config.PLAYER_JUMP_HEIGHT,
            gravity=config.PLAYER_GRAVITY,
            mouse_sensitivity=config.MOUSE_SENSITIVITY,
            position=spawn_pos,
            collider='capsule'
        )
        mouse.locked = True
        mouse.visible = False
        print(f"[Main] Player créé à {spawn_pos}")
    else:
        # Fallback si zone pas prête
        invoke(create_player_after_zone, delay=0.1)

invoke(create_player_after_zone, delay=0.1)


# --- INPUT GLOBAL ---
def input(key):
    if key == 'escape':
        # Toggle souris (pause menu basique)
        mouse.locked = not mouse.locked
        mouse.visible = not mouse.visible
    elif key == 'f11':
        window.fullscreen = not window.fullscreen


def update():
    # Debug : afficher zone actuelle
    if zone_manager.current_zone_name:
        pass  # HUD géré par ZoneManager


if __name__ == '__main__':
    print("=== MAZE GAME - Phase 2 ===")
    print("Contrôles : ZQSD/Flèches = bouger | Souris = regarder | Espace = sauter")
    print("            Échap = pause/souris | F11 = plein écran")
    print("Zone 1 : Trouve les 4 chiffres (7,2,4,1) -> Keypad code 7241")
    print("Zone 2 : Marche jusqu'au bout du couloir")
    print("=============================")
    app.run()