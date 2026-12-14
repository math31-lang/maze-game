#version 140

// DECAL PROJECTION SHADER
// Projette jusqu'à MAX_DECALS textures sur la géométrie
// Chaque decal = une boîte de projection (matrice 4x4) + texture + couleur

uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelViewMatrix;
uniform mat4 p3d_ProjectionMatrix;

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