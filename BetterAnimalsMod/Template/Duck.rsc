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
	String _spriteName = "DucksSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Ducks";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 400;

	// how much is sold in a single sale
	int _stackCount = 12;
	int _minStackCount = 8;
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
	String _spriteName = "Duck";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Ducks";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialRawDuck.rsc"
		"Template/RawMaterialFeathers.rsc"
		"Template/RawMaterialRawDuck.rsc"
		"Template/RawMaterialFeathers.rsc"
	]
	
	int _roamSize = 5;
	int _requiredArea = 6;
	
	float _maxAge = 6.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.4;
	float _offspringTerm = 0.72;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\DuckAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Duck1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DuckAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Duck2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DuckAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Duck3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DuckAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Duck4Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DuckAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Duck5Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{
	ComponentDescription _additionalRawMaterial = "Template/RawMaterialDuckEgg.rsc";
	float _additionalCreateInMonths = 1.5;
	ResourceLimit _resourceLimit = Food;
}
