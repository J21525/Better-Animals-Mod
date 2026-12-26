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
	String _spriteName = "GoatsSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Goats";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 600;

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
	String _spriteName = "Goat";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Goats";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialMutton.rsc"
		"Template/RawMaterialLeather.rsc"
	]
	
	int _roamSize = 6;
	int _requiredArea = 12;
	
	float _maxAge = 8.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 1.0;
	float _offspringTerm = 0.5;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{ 
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh 
			[ 
				"Models\GoatMesh.rsc" 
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
