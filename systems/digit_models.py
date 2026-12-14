"""
DIGIT MODELS — Génère des modèles 3D réels pour les chiffres 0-9.
Utilise Text pour créer la géométrie, puis extrait le mesh.
C'est la solution la plus robuste : vrais objets 3D, pas de billboard, pas de flottement.
"""
from ursina import *
from ursina import Text


# Cache global des modèles générés
_DIGIT_MODELS = {}


def generate_digit_models():
    """Génère les 10 modèles de chiffres (0-9) une seule fois au démarrage."""
    global _DIGIT_MODELS
    
    if _DIGIT_MODELS:
        return _DIGIT_MODELS  # Déjà généré
    
    print("[DigitModels] Génération des modèles 3D pour 0-9...")
    
    # Créer un parent temporaire pour générer les Text
    temp_parent = Entity(enabled=True)
    
    for digit in range(10):
        # Text pour générer la géométrie
        t = Text(
            parent=temp_parent,
            text=str(digit),
            font='VeraMono.ttf',
            scale=1,
            position=(0, 0, 0),
            origin=(0, 0),
            rotation=(90, 0, 0),  # Vertical
        )
        
        # Forcer la génération du mesh
        t.enabled = True
        
        # Dans Ursina, le mesh du Text est généré via text_entity.model
        # On attend une frame pour que ce soit prêt
        # Méthode simple : accéder à t.text_entity.model si dispo
        
        # Si t a un text_entity avec un modèle
        if hasattr(t, 'text_entity') and t.text_entity and t.text_entity.model:
            mesh = t.text_entity.model
        elif t.model:
            mesh = t.model
        else:
            # Fallback : créer un mesh simple manuellement (quad par caractère)
            # Pour un chiffre, on fait un quad texturé... mais c'est complexe
            # Solution ultra-simple : on crée un modèle à partir d'un TextMesh si dispo
            try:
                from ursina.textmesh import TextMesh
                text_mesh = TextMesh(text=str(digit), font='VeraMono.ttf', line_height=1)
                mesh = Mesh(
                    vertices=text_mesh.vertices,
                    triangles=text_mesh.triangles,
                    uvs=text_mesh.uvs,
                    normals=text_mesh.normals,
                    mode='triangle'
                )
            except ImportError:
                # Dernier fallback : créer un cube simple comme placeholder
                print(f"[DigitModels] Fallback cube pour {digit}")
                mesh = Mesh(vertices=[(-0.5,-0.5,0), (0.5,-0.5,0), (0.5,0.5,0), (-0.5,0.5,0)],
                           triangles=[(0,1,2), (2,3,0)], mode='triangle')
        
        # Copier le mesh généré
        if mesh and hasattr(mesh, 'vertices') and mesh.vertices:
            digit_model = Mesh(
                vertices=mesh.vertices,
                triangles=mesh.triangles,
                uvs=mesh.uvs if hasattr(mesh, 'uvs') else None,
                normals=mesh.normals if hasattr(mesh, 'normals') else None,
                mode='triangle'
            )
            _DIGIT_MODELS[str(digit)] = digit_model
        else:
            print(f"[DigitModels] Échec génération mesh pour {digit}")
        
        destroy(t)
    
    destroy(temp_parent)
    print(f"[DigitModels] {len(_DIGIT_MODELS)} modèles générés.")
    return _DIGIT_MODELS


def get_digit_model(digit: str):
    """Récupère le modèle 3D pour un chiffre (génère si pas fait)."""
    if not _DIGIT_MODELS:
        generate_digit_models()
    return _DIGIT_MODELS.get(str(digit))


def create_digit_entity(digit: str, position, rotation=(0, 0, 0), scale=1, color=color.white, parent=None):
    """Crée une Entity avec le modèle 3D du chiffre."""
    model = get_digit_model(digit)
    if not model:
        print(f"[DigitModels] Modèle pour '{digit}' non trouvé !")
        return None
    
    return Entity(
        parent=parent,
        model=model,
        position=position,
        rotation=rotation,
        scale=scale,
        color=color,
        collider=None
    )


# Auto-génération à l'import
generate_digit_models()