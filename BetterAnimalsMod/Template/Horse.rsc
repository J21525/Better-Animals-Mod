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
	String _spriteName = "HorsesSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Horses";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 1200;

	// how much is sold in a single sale
	int _stackCount = 6;
	int _minStackCount = 3;
}

CharacterDescription character
{
	float _headingOffset = 90.0;
	float _turnFilter = 0.95;
}

SelectDescription select
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "Horse";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Horses";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialVenison.rsc"
		"Template/RawMaterialLeather.rsc"
	]
	
	int _roamSize = 7;
	int _requiredArea = 20;
	
	float _maxAge = 15.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 2.0;
	float _offspringTerm = 1.0;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\FarmHorseAnims.rsc";
			GraphicsMesh _mesh
			[
				"Models\FarmHorseMesh.rsc"
			]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = false;
}

LivestockDescription livestock
{
}
