#version 140

// DECAL FRAGMENT SHADER
// Applique les decals projetés sur la surface

uniform sampler2D p3d_Texture0;  // Texture de base du mur
uniform vec4 p3d_ColorScale;     // Couleur de base

// Paramètres decals (max 8 decals simultanés)
#define MAX_DECALS 8
uniform int u_decal_count;
uniform mat4 u_decal_projectors[MAX_DECALS];  // Matrices de projection (world -> decal UV)
uniform sampler2D u_decal_textures[MAX_DECALS];
uniform vec4 u_decal_colors[MAX_DECALS];      // Couleur + alpha (w = alpha)

in vec2 texcoord;
in vec3 world_pos;
in vec3 world_normal;

out vec4 fragColor;

void main() {
    // Couleur de base du mur
    vec4 base_color = texture(p3d_Texture0, texcoord) * p3d_ColorScale;
    vec4 final_color = base_color;
    
    // Appliquer chaque decal
    for (int i = 0; i < u_decal_count; i++) {
        // Projeter la position monde dans l'espace du decal
        vec4 decal_coord = u_decal_projectors[i] * vec4(world_pos, 1.0);
        
        // Perspective divide
        if (decal_coord.w != 0.0) {
            decal_coord.xyz /= decal_coord.w;
        }
        
        // Vérifier si dans la boîte de projection (cube [-1,1]³)
        if (decal_coord.x >= -1.0 && decal_coord.x <= 1.0 &&
            decal_coord.y >= -1.0 && decal_coord.y <= 1.0 &&
            decal_coord.z >= -1.0 && decal_coord.z <= 1.0) {
            
            // Convertir en UV [0,1]
            vec2 uv = decal_coord.xy * 0.5 + 0.5;
            
            // Échantillonner la texture du decal
            vec4 decal_tex = texture(u_decal_textures[i], uv);
            vec4 decal_color = u_decal_colors[i] * decal_tex;
            
            // Blend : alpha over
            final_color = mix(final_color, decal_color, decal_color.a);
        }
    }
    
    fragColor = final_color;
}