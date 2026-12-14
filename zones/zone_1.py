"""
ZONE 1 — Labyrinthe principal avec keypad à la sortie.
Code : 7241
Indices : 7, 2, 4, 1 peints sur les murs le long du chemin (SHADER DECALS).
"""
from ursina import *
import config
from zones.zone_base import ZoneBase
from systems.decal_manager import get_decal_manager


class Zone1(ZoneBase):
    def __init__(self, on_complete, **kwargs):
        super().__init__("zone_1", on_complete, **kwargs)

    def setup_environment(self):
        """Construit le labyrinthe depuis config.MAZE_LAYOUT + applique shader decals aux murs."""
        # Initialiser DecalManager
        from systems.decal_manager import get_decal_manager
        self.decal_manager = get_decal_manager()
        
        # Sol
        Entity(
            parent=self,
            model='plane',
            scale=(config.MAZE_SIZE * config.CELL_SIZE * 2, 1, config.MAZE_SIZE * config.CELL_SIZE * 2),
            color=config.COLORS["floor"],
            texture='white_cube',
            collider='box'
        )

        # Plafond (visuel uniquement)
        Entity(
            parent=self,
            model='plane',
            scale=(config.MAZE_SIZE * config.CELL_SIZE * 2, 1, config.MAZE_SIZE * config.CELL_SIZE * 2),
            y=config.WALL_HEIGHT,
            rotation_x=180,
            color=config.COLORS["ceiling"],
            texture='white_cube'
        )

        # Murs extérieurs
        self._build_boundary_walls()

        # Murs intérieurs depuis layout
        self._build_maze_from_layout()

        # Appliquer shader decal à TOUS les murs de cette zone
        self._apply_decal_shader_to_walls()

        # Lumière
        DirectionalLight(parent=self, y=10, z=5, rotation=(45, -45, 0), shadows=True)
        AmbientLight(parent=self, color=color.rgb(100, 100, 100))

    def _apply_decal_shader_to_walls(self):
        """Applique le shader decal à tous les murs de la zone."""
        # Trouver tous les murs (entités avec collider box, couleur wall, parent=self)
        walls = []
        for entity in self.children:
            if (hasattr(entity, 'collider') and entity.collider and 
                hasattr(entity, 'color') and entity.color == config.COLORS["wall"]):
                walls.append(entity)
            # Aussi les murs extérieurs (wall_dark)
            elif (hasattr(entity, 'collider') and entity.collider and 
                  hasattr(entity, 'color') and entity.color == config.COLORS["wall_dark"]):
                walls.append(entity)
        
        if walls:
            self.decal_manager.apply_to_walls(walls)
            print(f"[Zone1] Shader decal appliqué à {len(walls)} murs")
            # Stocker pour référence
            self._decal_walls = walls
        else:
            print("[Zone1] ATTENTION: Aucun mur trouvé pour shader decal")
            self._decal_walls = []

    def _build_boundary_walls(self):
        """Murs périphériques du labyrinthe."""
        half = config.MAZE_SIZE * config.CELL_SIZE
        h = config.WALL_HEIGHT
        t = config.WALL_THICKNESS

        # Nord
        Entity(parent=self, model='cube', scale=(half * 2, h, t),
               position=(0, h/2, half), color=config.COLORS["wall_dark"], collider='box')
        # Sud
        Entity(parent=self, model='cube', scale=(half * 2, h, t),
               position=(0, h/2, -half), color=config.COLORS["wall_dark"], collider='box')
        # Est
        Entity(parent=self, model='cube', scale=(t, h, half * 2),
               position=(half, h/2, 0), color=config.COLORS["wall_dark"], collider='box')
        # Ouest
        Entity(parent=self, model='cube', scale=(t, h, half * 2),
               position=(-half, h/2, 0), color=config.COLORS["wall_dark"], collider='box')

    def _build_maze_from_layout(self):
        """Génère les murs intérieurs depuis config.MAZE_LAYOUT."""
        layout = config.MAZE_LAYOUT
        rows = len(layout)
        cols = len(layout[0])
        half_w = (cols * config.CELL_SIZE) / 2
        half_h = (rows * config.CELL_SIZE) / 2

        for gz, row in enumerate(layout):
            for gx, cell in enumerate(row):
                if cell == 1:
                    # Position monde (centré sur 0,0)
                    wx = (gx - cols/2 + 0.5) * config.CELL_SIZE
                    wz = (gz - rows/2 + 0.5) * config.CELL_SIZE
                    Entity(
                        parent=self,
                        model='cube',
                        scale=(config.CELL_SIZE, config.WALL_HEIGHT, config.CELL_SIZE),
                        position=(wx, config.WALL_HEIGHT/2, wz),
                        color=config.COLORS["wall"],
                        collider='box',
                        texture='white_cube'
                    )

    def setup_clues(self):
        """Place les 4 indices (chiffres) le long du chemin optimal."""
        # Indices : (grille_x, grille_z, chiffre)
        # Positionnées sur des MURS (case=1) adjacents aux couloirs
        clues_data = [
            # 7 : Mur au début du couloir principal (mur en (1,1) face sud)
            (1, 1, '7'),
            # 2 : Mur à l'intersection centrale (mur en (3,4) face est)
            (3, 4, '2'),
            # 4 : Mur dans le cul-de-sac avant la sortie (mur en (7,6) face nord)
            (7, 6, '4'),
            # 1 : Mur à côté de la porte de sortie (mur de bordure EST en (9,8) face ouest)
            (9, 8, '1'),
        ]

        for gx, gz, digit in clues_data:
            self._create_clue(gx, gz, digit)

    def _create_clue(self, gx: int, gz: int, digit: str):
        """Crée un chiffre via SHADER DECAL projeté sur la face du mur qui donne sur le couloir."""
        layout = config.MAZE_LAYOUT
        rows = len(layout)
        cols = len(layout[0])

        # Centre de la case mur
        wx = (gx - cols/2 + 0.5) * config.CELL_SIZE
        wz = (gz - rows/2 + 0.5) * config.CELL_SIZE
        wall_center = Vec3(wx, 0, wz)

        # Trouver quelle face du mur donne sur un couloir (case = 0)
        # Vérifier les 4 voisins : N(0,-1), S(0,1), E(1,0), W(-1,0)
        face_normal = None
        
        # Nord (gz - 1)
        if gz > 0 and layout[gz - 1][gx] == 0:
            face_normal = Vec3(0, 0, 1)  # Face Nord (regarde vers -Z)
        # Sud (gz + 1)
        elif gz < rows - 1 and layout[gz + 1][gx] == 0:
            face_normal = Vec3(0, 0, -1)  # Face Sud (regarde vers +Z)
        # Est (gx + 1)
        elif gx < cols - 1 and layout[gz][gx + 1] == 0:
            face_normal = Vec3(-1, 0, 0)  # Face Est (regarde vers -X)
        # Ouest (gx - 1)
        elif gx > 0 and layout[gz][gx - 1] == 0:
            face_normal = Vec3(1, 0, 0)  # Face Ouest (regarde vers +X)
        
        if face_normal is None:
            print(f"[Zone1] ATTENTION: Mur ({gx},{gz}) n'a pas de voisin couloir !")
            face_normal = Vec3(0, 0, 1)  # Fallback

        # Position du decal = centre du mur + offset vers la face + hauteur
        face_offset = 1.02
        decal_pos = wall_center + face_normal * face_offset
        decal_pos = Vec3(decal_pos.x, config.WALL_HEIGHT * 0.6, decal_pos.z)
        
        # Rotation du decal pour faire face au joueur (regarde vers -face_normal)
        if face_normal == Vec3(0, 0, 1):      # Face Nord
            decal_rot = Vec3(0, 180, 0)
        elif face_normal == Vec3(0, 0, -1):   # Face Sud
            decal_rot = Vec3(0, 0, 0)
        elif face_normal == Vec3(-1, 0, 0):   # Face Est
            decal_rot = Vec3(0, -90, 0)
        elif face_normal == Vec3(1, 0, 0):    # Face Ouest
            decal_rot = Vec3(0, 90, 0)
        else:
            decal_rot = Vec3(0, 0, 0)
        
        # Taille de la boîte de projection (cube)
        decal_scale = Vec3(2.5, 2.0, 2.0)
        
        # Charger texture du chiffre
        texture_path = f"assets/decals/digit_{digit}.png"
        try:
            texture = load_texture(texture_path)
        except:
            print(f"[Zone1] Texture {texture_path} non trouvée, génération...")
            from systems.digit_decals import generate_digit_textures, get_digit_texture
            generate_digit_textures()
            texture = get_digit_texture(digit)
        
        # DEBUG wireframe DÉSACTIVÉ - seulement le shader decal
        # (les cubes wireframe suivaient la caméra bizarrement)
        pass
        
        # Ajouter via DecalManager
        dm = get_decal_manager()
        index = dm.add_decal(
            texture=texture,
            position=decal_pos,
            rotation=decal_rot,
            scale=decal_scale,
            color=config.COLORS["clue"],
            alpha=1.0
        )
        
        if index is not None:
            self.clues.append(('decal', index))
            print(f"[Zone1] Decal {digit} créé à {decal_pos}, face_normal={face_normal}, rot={decal_rot}")
        else:
            print(f"[Zone1] Échec création decal shader chiffre {digit}")

    def get_keypad_position(self):
        """Porte de sortie à la case (8, 8) = grille [8][8] = 0 (couloir)."""
        layout = config.MAZE_LAYOUT
        rows = len(layout)
        cols = len(layout[0])
        gx, gz = 8, 8

        wx = (gx - cols/2 + 0.5) * config.CELL_SIZE
        wz = (gz - rows/2 + 0.5) * config.CELL_SIZE

        # Porte face au sud (vers le centre du labyrinthe)
        return Vec3(wx, 0, wz), Vec3(0, 180, 0)

    def get_spawn_position(self):
        """Spawn case (1, 1) = premier couloir. Y=5 pour tomber sur le sol."""
        layout = config.MAZE_LAYOUT
        rows = len(layout)
        cols = len(layout[0])
        gx, gz = 1, 1

        wx = (gx - cols/2 + 0.5) * config.CELL_SIZE
        wz = (gz - rows/2 + 0.5) * config.CELL_SIZE

        return Vec3(wx, 5, wz)  # Y=5 : tombe sur le sol (y=0)


def create_zone(on_complete):
    """Factory function appelée par ZoneManager."""
    return Zone1(on_complete=on_complete)