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
	String _spriteName = "RabbitsSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Rabbits";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 300;

	// how much is sold in a single sale
	int _stackCount = 16;
	int _minStackCount = 10;
}

CharacterDescription character
{
	float _headingOffset = 90.0;
	float _turnFilter = 0.95;
}

SelectDescription select
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "Rabbit";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Rabbits";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialChicken.rsc"
	]
	
	int _roamSize = 4;
	int _requiredArea = 4;
	
	float _maxAge = 3.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.3;
	float _offspringTerm = 0.15;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{ 
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh 
			[ 
				"Models\RabbitMesh.rsc" 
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
