// layout of the entity
ComponentDescription resource
{
	// how often to update
	UpdatePriority _updatePriority = Fifth;
	
	// declare types that will be used
	Description _descriptions
	[
		"value",

		"model",
		"character",
		"animal",
		"select",
		"livestock",
	]
}

ValueDescription value
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "GuineaPigsSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "GuineaPigs";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 200;

	// how much is sold in a single sale
	int _stackCount = 20;
	int _minStackCount = 12;
}

CharacterDescription character
{
	float _headingOffset = 90.0;
	float _turnFilter = 0.97;
	float _defaultAnimationBlendTime = 1.2;
}

SelectDescription select
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "GuineaPig";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "GuineaPigs";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialRawGuineaPig.rsc"
		"Template/RawMaterialRawGuineaPig.rsc"
	]
	
	int _roamSize = 3;
	int _requiredArea = 6;
	
	float _maxAge = 3.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.25;
	float _offspringTerm = 0.18;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\GuineaPigAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_GuineaPig1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GuineaPigAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_GuineaPig2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GuineaPigAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_GuineaPig3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GuineaPigAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_GuineaPig4Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GuineaPigAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_GuineaPig5Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{

}
