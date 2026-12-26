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
	String _spriteName = "TurkeysSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Turkeys";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 500;

	// how much is sold in a single sale
	int _stackCount = 10;
	int _minStackCount = 6;
}

CharacterDescription character
{
	float _headingOffset = 90.0;
	float _turnFilter = 0.95;
}

SelectDescription select
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "Turkey";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Turkeys";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialChicken.rsc"
	]
	
	int _roamSize = 5;
	int _requiredArea = 8;
	
	float _maxAge = 4.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.6;
	float _offspringTerm = 0.3;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{ 
			AnimationGroup _animations = "Models\TurkeyAnims.rsc";
			GraphicsMesh _mesh 
			[ 
				"Models\TurkeyMesh.rsc" 
			] 
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;	
	bool _randomIndex = false;
}

LivestockDescription livestock
{
	ComponentDescription _additionalRawMaterial = "Template\RawMaterialEgg.rsc";
	float _additionalCreateInMonths = 1.0;
	ResourceLimit _resourceLimit = Food;
	ResourceLimit _resourceLimit = Food;
}
