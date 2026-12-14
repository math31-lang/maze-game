"""
HUD — Crosshair + nom zone + win screen.
"""
from ursina import *
import config


# Références globales pour mise à jour depuis ZoneManager
_zone_text_entity = None
_crosshair_entities = []


def init_hud():
    """Initialise le HUD (appelé une fois au démarrage)."""
    global _zone_text_entity, _crosshair_entities

    # Crosshair (deux traits croisés)
    crosshair1 = Entity(
        parent=camera.ui,
        model='quad',
        color=color.white,
        scale=(0.002, 0.03),
        position=(0, 0),
        rotation_z=0
    )
    crosshair2 = Entity(
        parent=camera.ui,
        model='quad',
        color=color.white,
        scale=(0.002, 0.03),
        position=(0, 0),
        rotation_z=90
    )
    _crosshair_entities = [crosshair1, crosshair2]

    # Texte zone en haut au centre
    _zone_text_entity = Text(
        text='ZONE 1 / 2',
        position=(0, 0.45),
        origin=(0, 0),
        scale=1.5,
        color=color.white,
        background=True,
        background_color=color.rgba(0, 0, 0, 0.5)
    )


def update_zone_text(text: str):
    """Met à jour le nom de zone affiché."""
    global _zone_text_entity
    if _zone_text_entity:
        _zone_text_entity.text = text


def show_win_screen():
    """Affiche l'écran de victoire final."""
    # Fond semi-transparent
    bg = Entity(
        parent=camera.ui,
        model='quad',
        color=color.rgba(0, 0, 0, 0.85),
        scale=(2, 2),
        z=5
    )

    # Texte principal
    title = Text(
        parent=camera.ui,
        text='VICTOIRE !',
        position=(0, 0.15),
        origin=(0, 0),
        scale=5,
        color=config.COLORS["success"],
        z=4
    )

    # Sous-texte
    subtitle = Text(
        parent=camera.ui,
        text='Toutes les zones terminées.',
        position=(0, -0.05),
        origin=(0, 0),
        scale=2,
        color=color.white,
        z=4
    )

    # Bouton quitter
    quit_btn = Button(
        parent=camera.ui,
        text='QUITTER',
        position=(0, -0.25),
        scale=(0.3, 0.08),
        color=config.COLORS["keypad_btn"],
        highlight_color=config.COLORS["keypad_btn_hover"],
        pressed_color=config.COLORS["keypad_btn_press"],
        text_color=color.white,
        text_scale=1.5,
        z=4
    )
    quit_btn.on_click = application.quit

    # Cacher crosshair
    for c in _crosshair_entities:
        c.enabled = False

    # Déverrouiller souris
    mouse.locked = False
    mouse.visible = True


def hide_crosshair():
    for c in _crosshair_entities:
        c.enabled = False


def show_crosshair():
    for c in _crosshair_entities:
        c.enabled = True