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
	String _spriteName = "PigsSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Pigs";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 700;

	// how much is sold in a single sale
	int _stackCount = 8;
	int _minStackCount = 4;
}

CharacterDescription character
{
	float _headingOffset = 90.0;
	float _turnFilter = 0.95;
}

SelectDescription select
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "Pig";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Pigs";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialBeef.rsc"
		"Template/RawMaterialLeather.rsc"
	]
	
	int _roamSize = 5;
	int _requiredArea = 12;
	
	float _maxAge = 6.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.8;
	float _offspringTerm = 0.35;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\PigAnims.rsc";
			GraphicsMesh _mesh
			[
				"Models\BA_Pig1Mesh.rsc"
				"Models\BA_Pig2Mesh.rsc"
				"Models\BA_Pig3Mesh.rsc"
			]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{
}
