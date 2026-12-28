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
	float _turnFilter = 0.97;
	float _defaultAnimationBlendTime = 1.2;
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
		"Template/RawMaterialRawTurkey.rsc"
		"Template/RawMaterialFeathers.rsc"
		"Template/RawMaterialRawTurkey.rsc"
		"Template/RawMaterialFeathers.rsc"
	]
	
	int _roamSize = 5;
	int _requiredArea = 8;
	
	float _maxAge = 6.5;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.6;
	float _offspringTerm = 0.7;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\TurkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Turkey1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\TurkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Turkey2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\TurkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Turkey3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\TurkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Turkey4Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{
	ComponentDescription _additionalRawMaterial = "Template/RawMaterialTurkeyEgg.rsc";
	float _additionalCreateInMonths = 2.0;
	ResourceLimit _resourceLimit = Food;
}
