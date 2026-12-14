"""
ZONE BASE — Classe mère pour toutes les zones.
Factorise : environnement, indices, keypad, nettoyage.
"""
from ursina import *
import config
from systems.keypad import Keypad
from ursina.prefabs.first_person_controller import FirstPersonController


class ZoneBase(Entity):
    """
    Classe de base pour une zone.
    Chaque zone doit implémenter :
    - setup_environment() : murs, sol, plafond, lumière
    - setup_clues() : place les indices visuels (chiffres, notes)
    - get_keypad_position() : retourne (position, rotation) du keypad
    - get_spawn_position() : retourne position de spawn joueur
    """

    def __init__(self, zone_name: str, on_complete, **kwargs):
        super().__init__(**kwargs)
        self.zone_name = zone_name
        self.on_complete = on_complete
        self.keypad = None
        self.clues = []
        self.door = None
        self.trigger = None

        # Construire la zone
        self.setup_environment()
        self.setup_clues()
        self.setup_keypad()
        self.setup_trigger()

    # --- Méthodes à OVERRIDE par zone fille ---

    def setup_environment(self):
        """Crée sol, murs, plafond, lumières. Doit être implémenté."""
        raise NotImplementedError

    def setup_clues(self):
        """Place les indices visuels (chiffres peints, notes). Doit être implémenté."""
        raise NotImplementedError

    def get_keypad_position(self):
        """Retourne (position_vec3, rotation_vec3) pour le keypad. Doit être implémenté."""
        raise NotImplementedError

    def get_spawn_position(self):
        """Retourne Vec3 position de spawn joueur. Doit être implémenté."""
        raise NotImplementedError

    # --- Méthodes communes ---

    def setup_keypad(self):
        """Crée porte + keypad à la position définie."""
        pos, rot = self.get_keypad_position()

        # Porte (visuelle, pas de collider = le trigger gère l'ouverture)
        self.door = Entity(
            parent=self,
            model='cube',
            scale=(config.CELL_SIZE * 0.8, config.WALL_HEIGHT * 0.9, 0.3),
            position=pos + Vec3(0, config.WALL_HEIGHT * 0.45, 0),
            rotation=rot,
            color=config.COLORS["door"],
            texture='white_cube'
        )

        # Keypad collé à la porte (côté joueur)
        keypad_pos = pos + Vec3(0, 1.5, -1.5)  # Devant la porte, hauteur main
        self.keypad = Keypad(
            zone_name=self.zone_name,
            on_success=self._on_keypad_success,
            position=keypad_pos,
            parent=self
        )
        # Orienter keypad vers joueur
        self.keypad.panel.rotation_y = rot.y

    def setup_trigger(self):
        """Zone de détection devant la porte (SANS Entity physique = pas de blocage)."""
        pos, rot = self.get_keypad_position()
        # Position du trigger (devant la porte)
        self._trigger_pos = pos + Vec3(0, 1, -2)
        self._trigger_range = 2.5  # Distance d'activation
        
        # Créer un Entity factice juste pour porter le script (sans collider, sans model)
        self.trigger = Entity(parent=self, enabled=True)
        self.trigger.scripts.append(TriggerDetector(self._trigger_pos, self._trigger_range, self.keypad))

    def _on_keypad_success(self):
        """Appelé quand le code est validé."""
        print(f"[Zone {self.zone_name}] Code validé ! Ouverture porte...")
        # Animation porte (optionnelle)
        if self.door:
            self.door.animate_y(self.door.y + 5, duration=1, curve=curve.out_expo)
            invoke(destroy, self.door, delay=1)
        # Callback vers ZoneManager
        self.on_complete()

    def cleanup(self):
        """Appelé au déchargement de la zone."""
        # Nettoyer les decals via DecalManager
        for clue in self.clues:
            if isinstance(clue, tuple) and clue[0] == 'decal':
                try:
                    from systems.decal_manager import get_decal_manager
                    dm = get_decal_manager()
                    dm.remove_decal(clue[1])
                except:
                    pass
            else:
                destroy(clue)  # Ancien format
        
        if self.door:
            destroy(self.door)
        if self.trigger:
            destroy(self.trigger)
        if self.keypad:
            destroy(self.keypad.panel)
            destroy(self.keypad.input_catcher)
            destroy(self.keypad)


class TriggerDetector:
    """Détecteur d'entrée dans une zone (position + rayon, SANS Entity physique)."""
    def __init__(self, trigger_pos: Vec3, trigger_range: float, keypad):
        self.trigger_pos = trigger_pos
        self.trigger_range = trigger_range
        self.keypad = keypad
        self._inside = False
        self.enabled = True

    def update(self):
        if not self.enabled:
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

        if dist < self.trigger_range and not self._inside:
            self._inside = True
            self.keypad.open()
        elif dist >= self.trigger_range and self._inside:
            self._inside = False


def distance_xz(a: Vec3, b: Vec3) -> float:
    """Distance 2D (ignorant Y)."""
    return ((a.x - b.x) ** 2 + (a.z - b.z) ** 2) ** 0.5