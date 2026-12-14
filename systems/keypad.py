"""
KEYPAD — UI numérique + validation code.
S'ouvre via trigger devant une porte, appelle on_success(code) si bon.
"""
from ursina import *
import config

KEYPAD_SCALE = config.KEYPAD_SCALE


class Keypad(Entity):
    def __init__(self, zone_name: str, on_success, position=(0, 0, 0), **kwargs):
        super().__init__(**kwargs)
        self.zone_name = zone_name
        self.on_success = on_success
        self.target_code = config.ZONE_CODES.get(zone_name, "0000")
        self.buffer = ""
        self.is_open = False
        self.panel = None
        self.display_text = None
        self.buttons = {}
        self._build_ui()
        self.close()  # Caché au début

    def _build_ui(self):
        """Construit l'interface du keypad (parent = camera.ui pour overlay)."""
        self.panel = Entity(
            parent=camera.ui,
            model='quad',
            color=config.COLORS["keypad_bg"],
            scale=(0.5 * KEYPAD_SCALE, 0.65 * KEYPAD_SCALE),
            position=(0, 0),
            enabled=False,
            z=-1
        )

        # Affichage code (4 underscores)
        self.display_text = Text(
            parent=self.panel,
            text='_ ' * config.CODE_LENGTH,
            position=(-0.22, 0.25),
            scale=2.5,
            color=color.white,
            font='VeraMono.ttf'
        )

        # Grille boutons 0-9 + ENTER + CLEAR
        btn_positions = {
            '1': (-0.18, 0.12), '2': (0, 0.12), '3': (0.18, 0.12),
            '4': (-0.18, -0.03), '5': (0, -0.03), '6': (0.18, -0.03),
            '7': (-0.18, -0.18), '8': (0, -0.18), '9': (0.18, -0.18),
            'CLEAR': (-0.18, -0.33), '0': (0, -0.33), 'ENTER': (0.18, -0.33),
        }

        for label, (bx, by) in btn_positions.items():
            btn = Button(
                parent=self.panel,
                text=label,
                position=(bx, by),
                scale=(0.15, 0.12),
                color=config.COLORS["keypad_btn"],
                highlight_color=config.COLORS["keypad_btn_hover"],
                pressed_color=config.COLORS["keypad_btn_press"],
                text_color=color.white,
                text_scale=1.2,
            )
            btn.on_click = Func(self._on_button_click, label)
            self.buttons[label] = btn

        # Support clavier physique
        self._setup_keyboard_input()

    def _setup_keyboard_input(self):
        """Capture les touches clavier quand keypad ouvert."""
        # On utilise un Entity invisible qui capte input
        self.input_catcher = Entity(parent=self.panel, enabled=False)
        self.input_catcher.input = self._on_keyboard_input

    def _on_keyboard_input(self, key):
        if not self.is_open:
            return
        if key.isdigit():
            self._add_digit(key)
        elif key == 'enter':
            self._on_enter()
        elif key == 'backspace':
            self._on_clear()

    def _on_button_click(self, label: str):
        if label in '0123456789':
            self._add_digit(label)
        elif label == 'ENTER':
            self._on_enter()
        elif label == 'CLEAR':
            self._on_clear()

    def _add_digit(self, digit: str):
        if len(self.buffer) < config.CODE_LENGTH:
            self.buffer += digit
            self._update_display()
            Audio('click', volume=0.3, pitch=1.2)

    def _on_clear(self):
        self.buffer = ""
        self._update_display()
        Audio('click', volume=0.3, pitch=0.8)

    def _on_enter(self):
        if len(self.buffer) != config.CODE_LENGTH:
            self._shake_error()
            return

        if self.buffer == self.target_code:
            self._on_success()
        else:
            self._shake_error()

    def _on_success(self):
        Audio('click', volume=0.5, pitch=1.5)
        self.display_text.color = config.COLORS["success"]
        invoke(self.close, delay=0.4)
        invoke(self.on_success, delay=0.4)

    def _shake_error(self):
        """Animation shake + rouge sur erreur."""
        Audio('click', volume=0.5, pitch=0.5)
        self.display_text.color = config.COLORS["error"]
        # Shake panel
        orig_x = self.panel.x
        for i, offset in enumerate([-0.02, 0.02, -0.015, 0.015, -0.01, 0.01]):
            invoke(setattr, self.panel, 'x', orig_x + offset, delay=i * 0.04)
        invoke(setattr, self.panel, 'x', orig_x, delay=0.24)
        invoke(self._reset_display_color, delay=0.3)
        invoke(self._on_clear, delay=0.3)

    def _reset_display_color(self):
        self.display_text.color = color.white

    def _update_display(self):
        shown = ''.join(self.buffer) + '_' * (config.CODE_LENGTH - len(self.buffer))
        self.display_text.text = ' '.join(shown)

    def open(self):
        """Ouvre le keypad (appelé par trigger zone)."""
        if self.is_open:
            return
        self.is_open = True
        self.panel.enabled = True
        self.input_catcher.enabled = True
        mouse.locked = False
        mouse.visible = True
        self._on_clear()  # Reset buffer

    def close(self):
        """Ferme le keypad."""
        if not self.is_open:
            return
        self.is_open = False
        self.panel.enabled = False
        self.input_catcher.enabled = False
        mouse.locked = True
        mouse.visible = False


# Utilise config.KEYPAD_SCALE directement