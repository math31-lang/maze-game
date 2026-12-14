"""
ZONE MANAGER — Charge/décharge les zones, gère les transitions.
"""
from ursina import *
import config


class ZoneManager(Entity):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_zone = None
        self.current_zone_name = None
        self.zone_index = 0
        self.fade_overlay = None
        self._create_fade_overlay()

    def _create_fade_overlay(self):
        """Écran noir pour transitions."""
        self.fade_overlay = Entity(
            parent=camera.ui,
            model='quad',
            color=color.black,
            scale=(2, 2),
            z=10,
            enabled=False
        )

    def load_zone(self, zone_name: str):
        """Charge une zone par son nom (ex: 'zone_1')."""
        # Fade out
        self._fade(1, duration=0.3, callback=lambda: self._do_load_zone(zone_name))

    def _do_load_zone(self, zone_name: str):
        """Destruction ancienne zone + création nouvelle."""
        # Détruire zone actuelle
        if self.current_zone:
            destroy(self.current_zone)
            self.current_zone = None

        # Import dynamique du module zone
        try:
            module = __import__(f'zones.{zone_name}', fromlist=[zone_name])
        except ImportError as e:
            print(f"[ZoneManager] Erreur import zone '{zone_name}': {e}")
            return

        # Créer la zone (elle s'inscrit elle-même via callback on_complete)
        self.current_zone_name = zone_name
        self.current_zone = module.create_zone(self._on_zone_complete)
        self.zone_index = config.ZONE_ORDER.index(zone_name) if zone_name in config.ZONE_ORDER else 0

        # Mettre à jour HUD
        self._update_hud()

        # Fade in
        self._fade(0, duration=0.3)

    def _on_zone_complete(self):
        """Appelé par la zone quand le code est validé (ou trigger zone_2)."""
        print(f"[ZoneManager] Zone '{self.current_zone_name}' terminée !")
        next_index = self.zone_index + 1
        if next_index < len(config.ZONE_ORDER):
            next_zone = config.ZONE_ORDER[next_index]
            self.load_zone(next_zone)
        else:
            self._show_win_screen()

    def _update_hud(self):
        """Met à jour le texte de zone dans le HUD."""
        try:
            from ui.hud import update_zone_text
            zone_num = self.zone_index + 1
            total = len(config.ZONE_ORDER)
            update_zone_text(f"ZONE {zone_num} / {total}")
        except Exception:
            pass  # HUD pas encore chargé au tout début

    def _show_win_screen(self):
        """Affiche l'écran de victoire final."""
        try:
            from ui.hud import show_win_screen
            show_win_screen()
        except Exception:
            # Fallback simple
            Text(
                text='VICTOIRE !\nToutes les zones terminées.',
                origin=(0, 0),
                scale=3,
                color=config.COLORS["success"],
                background=True
            )

    def _fade(self, target_alpha: float, duration: float = 0.3, callback=None):
        """Fade in/out de l'overlay noir."""
        self.fade_overlay.enabled = True
        self.fade_overlay.animate('color', color.rgba(0, 0, 0, target_alpha), duration=duration, curve=curve.linear)
        if callback:
            invoke(callback, delay=duration)
        if target_alpha == 0:
            invoke(setattr, self.fade_overlay, 'enabled', False, delay=duration)