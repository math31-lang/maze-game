"""
DIGIT DECALS — Version manuelle : Entity + Quad + Texture projetée sur le mur.
Pas de Decal natif, on fait l'équivalent à la main.
"""
from ursina import *
from PIL import Image, ImageDraw, ImageFont
import os


# Cache global des textures générées
_DIGIT_TEXTURES = {}
_DECAL_ENTITIES = []


def generate_digit_textures():
    """Génère les 10 textures de chiffres (0-9) comme images PIL."""
    global _DIGIT_TEXTURES
    
    if _DIGIT_TEXTURES:
        return _DIGIT_TEXTURES
    
    print("[DigitDecals] Génération des textures pour 0-9...")
    
    # Créer dossier assets si pas existant
    assets_dir = os.path.join(os.path.dirname(__file__), '..', 'assets', 'decals')
    os.makedirs(assets_dir, exist_ok=True)
    
    # Police
    try:
        font = ImageFont.truetype("arial.ttf", 200)
    except:
        try:
            font = ImageFont.truetype("VeraMono.ttf", 200)
        except:
            font = ImageFont.load_default()
    
    for digit in range(10):
        # Image 512x512 avec fond transparent
        img = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        text = str(digit)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (512 - text_width) // 2
        y = (512 - text_height) // 2 - 20
        
        # Dessiner le chiffre en jaune/or
        draw.text((x, y), text, font=font, fill=(255, 200, 50, 255))
        
        # Sauvegarder
        texture_path = os.path.join(assets_dir, f'digit_{digit}.png')
        img.save(texture_path)
        
        # Charger comme texture Ursina
        _DIGIT_TEXTURES[str(digit)] = load_texture(texture_path)
        print(f"  -> digit_{digit}.png créé")
    
    print(f"[DigitDecals] {len(_DIGIT_TEXTURES)} textures générées.")
    return _DIGIT_TEXTURES


def get_digit_texture(digit: str):
    """Récupère la texture pour un chiffre."""
    if not _DIGIT_TEXTURES:
        generate_digit_textures()
    return _DIGIT_TEXTURES.get(str(digit))


def create_digit_decal_at_face(digit: str, wall_center, face_normal, wall_height=3, scale=1.5):
    """
    Crée un "decal" manuel : Entity + Quad + Texture devant la face du mur.
    
    Args:
        digit: chiffre '0'-'9'
        wall_center: Vec3 centre du mur (monde)
        face_normal: Vec3 normale de la face visible (ex: Vec3(0,0,1) = face Nord)
        wall_height: hauteur du mur
        scale: taille du chiffre sur le mur
    """
    texture = get_digit_texture(digit)
    if not texture:
        print(f"[DigitDecals] Texture pour '{digit}' non trouvée")
        return None
    
    # Position = centre du mur + décalage vers la face + hauteur
    face_offset = 1.05  # Juste devant la face (mur épais = 2, face à ±1)
    position = wall_center + face_normal * face_offset
    position = Vec3(position.x, wall_height * 0.6, position.z)
    
    # Créer l'entity parent
    decal_parent = Entity(
        parent=scene,
        position=position
    )
    
    # Le quad qui affiche la texture
    # Le quad regarde par défaut vers -Z (forward)
    # On doit l'orienter pour qu'il fasse face au joueur (regarde vers l'extérieur du mur)
    # Donc le quad doit regarder dans la direction OPPOSEE à la normale du mur
    # Si face_normal = (0,0,1) (face Nord, mur au nord), le quad regarde vers (0,0,-1) = rotation Y=180
    
    quad = Entity(
        parent=decal_parent,
        model='quad',
        texture=texture,
        scale=(scale, scale * 0.8),  # Largeur, hauteur (chiffres plus hauts que larges)
        position=(0, 0, 0),
        color=color.white,
        double_sided=True,  # Visible des deux côtés
        render_queue=1  # Au-dessus du mur
    )
    
    # Orienter le parent selon la face du mur
    # Le quad regarde vers -Z local. On veut qu'il regarde vers -face_normal.
    if face_normal == Vec3(0, 0, 1):      # Face Nord (mur au nord, face visible au sud)
        decal_parent.rotation_y = 180
    elif face_normal == Vec3(0, 0, -1):   # Face Sud
        decal_parent.rotation_y = 0
    elif face_normal == Vec3(1, 0, 0):    # Face Est (mur à l'est, face visible à l'ouest)
        decal_parent.rotation_y = -90
    elif face_normal == Vec3(-1, 0, 0):   # Face Ouest
        decal_parent.rotation_y = 90
    
    # Léger décalage en avant pour éviter z-fighting
    decal_parent.position += face_normal * 0.02
    
    _DECAL_ENTITIES.append(decal_parent)
    return decal_parent


def cleanup_decals():
    """Nettoie tous les decals créés."""
    for decal in _DECAL_ENTITIES:
        destroy(decal)
    _DECAL_ENTITIES.clear()


# Auto-génération à l'import
generate_digit_textures()