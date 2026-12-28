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
	String _spriteName = "DonkeysSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Donkeys";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 900;

	// how much is sold in a single sale
	int _stackCount = 6;
	int _minStackCount = 3;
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
	String _spriteName = "Donkey";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Donkeys";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialRawDonkey.rsc"
		"Template/RawMaterialDonkeySkin.rsc"
		"Template/RawMaterialRawDonkey.rsc"
		"Template/RawMaterialDonkeySkin.rsc"
	]
	
	int _roamSize = 7;
	int _requiredArea = 20;
	
	float _maxAge = 12.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 1.6;
	float _offspringTerm = 0.85;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\DonkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Donkey1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DonkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Donkey2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DonkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Donkey3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\DonkeyAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Donkey4Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{
	ComponentDescription _additionalRawMaterial = "Template/RawMaterialDonkeyMilk.rsc";
	float _additionalCreateInMonths = 0.8;
	ResourceLimit _resourceLimit = Food;
}
