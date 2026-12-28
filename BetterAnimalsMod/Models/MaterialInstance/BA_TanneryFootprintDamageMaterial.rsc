MaterialInstance resource
{
	Material _material = "Material\TerrainDecal\TerrainDamageDecalMaterial.rsc";
	Texture _textures
	[ 
		{
			String _name = "diffuse";
			ImageBuffer _texture = "Models\MaterialInstance\BA_TanneryFootprintTexture.rsc";
		}
		{
			String _name = "damage";
			ImageBuffer _texture = "Terrain\TiledDecals\DamageTexture.rsc";
		}
	]
}
