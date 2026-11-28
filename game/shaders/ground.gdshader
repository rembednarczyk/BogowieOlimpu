// The map's tiles (boot.gd _rebuild_tiles): each its colour from the vertex colour (terrain, road, roadblock, or
// the appeal view's tint); a road whose tile's appeal is above 3 (INSTANCE_CUSTOM.r = 2, boot.gd road_look) is
// paved in fine irregular stones, the same as the fountain's floor (tools/blender/bo_garden.py irregular_paving):
// slabs about 32 cm across (0.16 tiles), of limestone with blue-grey stone and marble among them, in narrow
// joints of mortar. The look follows the appeal (Z:156; S-008, eZeus eRoad::getTexture: the pretty road above 3).
shader_type spatial;

varying float v_kind;
varying vec3 v_world;

const float STONE = 0.16;  // tiles between the stones' middles (bo_garden.STONE_SIZE 0.32 m)

vec2 hash2(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453);
}

void vertex() {
	v_kind = INSTANCE_CUSTOM.r;
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(2.2));  // the colours are in sRGB (as the old StandardMaterial3D read them)
	if (v_kind > 1.5) {
		// Voronoi of jittered points, one a cell: the stone is the nearest point's, the joint where the two
		// nearest are about as near.
		vec2 p = v_world.xz / STONE;
		vec2 g = floor(p);
		float d1 = 8.0, d2 = 8.0;
		vec2 id = vec2(0.0);
		for (int j = -1; j <= 1; j++) {
			for (int i = -1; i <= 1; i++) {
				vec2 cell = g + vec2(float(i), float(j));
				vec2 q = cell + 0.5 + 0.76 * (hash2(cell) - 0.5);
				float d = length(p - q);
				if (d < d1) {
					d2 = d1;
					d1 = d;
					id = cell;
				} else if (d < d2) {
					d2 = d;
				}
			}
		}
		vec2 h = hash2(id + 17.3);
		// As bo_garden.irregular_paving: limestone, one in ten blue-grey, one in ten marble (bright in the sun: a
		// little dimmer here).
		vec3 stone = h.x < 0.1 ? vec3(0.90, 0.89, 0.85) : (h.x < 0.2 ? vec3(0.72, 0.74, 0.80) : vec3(0.82, 0.77, 0.66));
		stone = pow(stone, vec3(2.2)) * (0.82 + 0.24 * h.y);
		vec3 mortar = pow(vec3(0.70, 0.63, 0.52), vec3(2.2)) * 0.8;
		float joint = 1.0 - smoothstep(0.03, 0.08, d2 - d1);  // the joint about 1.2 cm wide
		// Far off a stone is a few pixels: the stones and joints fade to their mean, no glitter.
		float px = length(fwidth(p));
		float fade = smoothstep(0.08, 0.3, px);
		vec3 mean = mix(pow(vec3(0.82, 0.77, 0.66), vec3(2.2)), mortar, 0.15);
		c = mix(mix(stone, mortar, joint), mean, fade);
	}
	ALBEDO = c;
	ROUGHNESS = 0.9;
}
