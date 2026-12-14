"""
DECAL MANAGER — Système de decals par shader projection.
Gère jusqu'à 8 decals simultanés avec uniforms individuels (pas d'arrays).
"""
from ursina import *
from ursina import Shader
import config


class DecalManager(Entity):
    """Gère les decals projetés sur les murs."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.decals = []  # Liste des decals actifs
        self.max_decals = 8
        self.shader = None
        self._init_shader()
    
    def _init_shader(self):
        """Charge et compile le shader decal avec uniforms individuels."""
        vertex_shader = """
        #version 140
        uniform mat4 p3d_ModelViewProjectionMatrix;
        uniform mat4 p3d_ModelViewMatrix;
        uniform mat4 p3d_ModelMatrix;
        in vec4 p3d_Vertex;
        in vec2 p3d_MultiTexCoord0;
        in vec3 p3d_Normal;
        out vec2 texcoord;
        out vec3 world_pos;
        out vec3 world_normal;
        void main() {
            vec4 world = p3d_ModelViewMatrix * p3d_Vertex;
            world_pos = world.xyz;
            world_normal = normalize((p3d_ModelViewMatrix * vec4(p3d_Normal, 0.0)).xyz);
            texcoord = p3d_MultiTexCoord0.xy;
            gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
        }
        """
        
        # Fragment shader avec uniforms INDIVIDUELS (pas d'arrays)
        frag_uniforms = ""
        frag_loop = ""
        for i in range(self.max_decals):
            frag_uniforms += f"""
uniform mat4 u_decal_projector{i};
uniform sampler2D u_decal_texture{i};
uniform vec4 u_decal_color{i};
"""
            frag_loop += f"""
        // Decal {i}
        {{
            vec4 decal_coord = u_decal_projector{i} * vec4(world_pos, 1.0);
            if (decal_coord.w != 0.0) decal_coord.xyz /= decal_coord.w;
            if (decal_coord.x >= -1.0 && decal_coord.x <= 1.0 &&
                decal_coord.y >= -1.0 && decal_coord.y <= 1.0 &&
                decal_coord.z >= -1.0 && decal_coord.z <= 1.0) {{
                vec2 uv = decal_coord.xy * 0.5 + 0.5;
                vec4 decal_tex = texture(u_decal_texture{i}, uv);
                vec4 decal_color = u_decal_color{i} * decal_tex;
                final_color = mix(final_color, decal_color, decal_color.a);
            }}
        }}
"""
        
        fragment_shader = f"""
#version 140
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
uniform mat4 p3d_ModelMatrix;  // Matrice modèle (local -> monde)
{frag_uniforms}
in vec2 texcoord;
in vec4 p3d_Vertex;            // Position locale du vertex
in vec3 p3d_Normal;
out vec4 fragColor;
void main() {{
    // Position MONDE = ModelMatrix * vertex_local
    vec3 world_pos = (p3d_ModelMatrix * p3d_Vertex).xyz;
    
    vec4 base_color = texture(p3d_Texture0, texcoord) * p3d_ColorScale;
    vec4 final_color = base_color;
{frag_loop}
    fragColor = final_color;
}}
"""
        
        self.shader = Shader(language=Shader.GLSL, vertex=vertex_shader, fragment=fragment_shader)
        print("[DecalManager] Shader compilé avec uniforms individuels")
    
    def apply_to_wall(self, wall_entity):
        """Applique le shader decal à un mur."""
        wall_entity.shader = self.shader
        # Initialiser les uniforms
        wall_entity.set_shader_input("u_decal_count", 0)
        for i in range(self.max_decals):
            wall_entity.set_shader_input(f"u_decal_projector{i}", Mat4.ident_mat())
            wall_entity.set_shader_input(f"u_decal_color{i}", Vec4(1, 1, 1, 0))
        return wall_entity
    
    def apply_to_walls(self, walls):
        """Applique le shader à une liste de murs."""
        for wall in walls:
            self.apply_to_wall(wall)
    
    def add_decal(self, texture, position, rotation, scale, color=color.white, alpha=1.0):
        """
        Ajoute un decal projeté.
        
        Args:
            texture: Texture ou chemin vers image
            position: Vec3 centre de la projection (monde)
            rotation: Vec3 rotation en degrés (monde)
            scale: Vec3 taille de la boîte de projection (monde)
            color: Couleur du decal
            alpha: Transparence (0-1)
        """
        if len(self.decals) >= self.max_decals:
            print(f"[DecalManager] Max decals atteint ({self.max_decals})")
            return None
        
        # Matrice de projection world -> decal local
        from panda3d.core import TransformState
        ts = TransformState.make_pos_quat_scale(
            position,
            Quat(rotation),
            scale
        )
        mat = ts.get_mat()
        mat.invert_in_place()
        projector_matrix = mat
        
        # Charger texture si chemin
        if isinstance(texture, str):
            texture = load_texture(texture)
        
        decal_data = {
            'matrix': projector_matrix,
            'texture': texture,
            'color': Vec4(color.r, color.g, color.b, alpha)
        }
        
        self.decals.append(decal_data)
        self._update_shader_inputs()
        print(f"[DecalManager] Decal ajouté ({len(self.decals)}/{self.max_decals})")
        return len(self.decals) - 1
    
    def remove_decal(self, index):
        """Supprime un decal par son index."""
        if 0 <= index < len(self.decals):
            self.decals.pop(index)
            self._update_shader_inputs()
    
    def clear_all(self):
        """Supprime tous les decals."""
        self.decals.clear()
        self._update_shader_inputs()
    
    def _update_shader_inputs(self):
        """Met à jour les uniforms du shader sur TOUTES les entités qui l'utilisent."""
        identity_mat = Mat4.ident_mat()
        for entity in scene.entities:
            if entity.shader == self.shader:
                entity.set_shader_input("u_decal_count", len(self.decals))
                for i in range(self.max_decals):
                    if i < len(self.decals):
                        d = self.decals[i]
                        entity.set_shader_input(f"u_decal_projector{i}", d['matrix'])
                        entity.set_shader_input(f"u_decal_texture{i}", d['texture'])
                        entity.set_shader_input(f"u_decal_color{i}", d['color'])
                    else:
                        entity.set_shader_input(f"u_decal_projector{i}", identity_mat)
                        entity.set_shader_input(f"u_decal_color{i}", Vec4(1, 1, 1, 0))


# Instance globale
decal_manager = None


def get_decal_manager():
    """Récupère l'instance globale (crée si nécessaire)."""
    global decal_manager
    if decal_manager is None:
        decal_manager = DecalManager()
    return decal_manager