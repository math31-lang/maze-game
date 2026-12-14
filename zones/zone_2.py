"""
ZONE 2 — Couloir final simple, trigger de victoire à la fin.
Pas de keypad, juste marcher jusqu'au bout.
"""
from ursina import *
import config
from zones.zone_base import ZoneBase
from ursina.prefabs.first_person_controller import FirstPersonController


class Zone2(ZoneBase):
    def __init__(self, on_complete, **kwargs):
        super().__init__("zone_2", on_complete, **kwargs)

    def setup_environment(self):
        """Couloir droit 5 cases + salle finale."""
        corridor_length = 5  # cases
        cell = config.CELL_SIZE
        h = config.WALL_HEIGHT

        # Sol couloir + salle
        total_len = (corridor_length + 2) * cell  # +2 pour salle départ/fin
        Entity(
            parent=self,
            model='plane',
            scale=(cell * 3, 1, total_len),
            color=config.COLORS["floor"],
            texture='white_cube',
            collider='box'
        )

        # Plafond
        Entity(
            parent=self,
            model='plane',
            scale=(cell * 3, 1, total_len),
            y=h,
            rotation_x=180,
            color=config.COLORS["ceiling"],
            texture='white_cube'
        )

        # Murs latéraux (gauche/droite)
        for side in [-1, 1]:
            Entity(
                parent=self,
                model='cube',
                scale=(config.WALL_THICKNESS, h, total_len),
                position=(side * cell * 1.5, h/2, 0),
                color=config.COLORS["wall"],
                collider='box'
            )

        # Mur fond (au bout du couloir)
        Entity(
            parent=self,
            model='cube',
            scale=(cell * 3, h, config.WALL_THICKNESS),
            position=(0, h/2, total_len/2),
            color=config.COLORS["wall_dark"],
            collider='box'
        )

        # Mur départ (derrière le joueur)
        Entity(
            parent=self,
            model='cube',
            scale=(cell * 3, h, config.WALL_THICKNESS),
            position=(0, h/2, -total_len/2),
            color=config.COLORS["wall_dark"],
            collider='box'
        )

        # Lumière
        DirectionalLight(parent=self, y=10, z=5, rotation=(45, -45, 0), shadows=True)
        AmbientLight(parent=self, color=color.rgb(120, 120, 130))

        # Décoration : marqueurs de distance
        for i in range(corridor_length + 1):
            z = -total_len/2 + (i + 1) * cell
            # Ligne au sol
            Entity(
                parent=self,
                model='cube',
                scale=(cell * 2.8, 0.05, 0.1),
                position=(0, 0.03, z),
                color=config.COLORS["clue"]
            )

    def setup_clues(self):
        """Pas d'indices nécessaires, zone finale."""
        pass

    def get_keypad_position(self):
        """Pas de keypad dans zone 2, mais la méthode est requise."""
        # Retourne une position bidon (ne sera pas utilisée car pas de keypad)
        return Vec3(0, 0, 0), Vec3(0, 0, 0)

    def get_spawn_position(self):
        """Spawn au début du couloir (côté sud). Y=5 pour tomber sur le sol."""
        corridor_length = 5
        cell = config.CELL_SIZE
        total_len = (corridor_length + 2) * cell
        return Vec3(0, 5, -total_len/2 + cell)

    def setup_keypad(self):
        """Override : pas de keypad ni porte dans zone 2.
        À la place : trigger de victoire au bout du couloir (SANS Entity physique)."""
        corridor_length = 5
        cell = config.CELL_SIZE
        total_len = (corridor_length + 2) * cell
        win_z = total_len/2 - cell  # Juste avant le mur du fond

        # Position du trigger de victoire
        self._win_trigger_pos = Vec3(0, 1.5, win_z)
        self._win_trigger_range = 2.0
        
        # Entity factice pour porter le script
        self.trigger = Entity(parent=self, enabled=True)
        self.trigger.scripts.append(WinTriggerDetector(self._win_trigger_pos, self._win_trigger_range, self.on_complete))


class WinTriggerDetector:
    """Détecte l'arrivée du joueur au bout du couloir (position + rayon, SANS Entity physique)."""
    def __init__(self, trigger_pos: Vec3, trigger_range: float, on_win):
        self.trigger_pos = trigger_pos
        self.trigger_range = trigger_range
        self.on_win = on_win
        self._triggered = False
        self.enabled = True

    def update(self):
        if not self.enabled or self._triggered:
            return
        # Trouver le player
        player = None
        for e in scene.entities:
            if isinstance(e, FirstPersonController):
                player = e
                break
        if not player:
            return

        # Distance 2D au point de trigger
        dx = player.x - self.trigger_pos.x
        dz = player.z - self.trigger_pos.z
        dist = (dx * dx + dz * dz) ** 0.5

        if dist < self.trigger_range:
            self._triggered = True
            print("[Zone 2] Arrivée au bout du couloir ! Victoire !")
            self.on_win()


def create_zone(on_complete):
    """Factory function appelée par ZoneManager."""
    return Zone2(on_complete=on_complete)