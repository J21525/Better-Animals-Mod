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
	float _turnFilter = 0.97;
	float _defaultAnimationBlendTime = 1.2;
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
		"Template/RawMaterialRawGoat.rsc"
		"Template/RawMaterialGoatSkin.rsc"
		"Template/RawMaterialRawGoat.rsc"
		"Template/RawMaterialGoatSkin.rsc"
	]
	
	int _roamSize = 6;
	int _requiredArea = 12;
	
	float _maxAge = 8.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 1.0;
	float _offspringTerm = 0.78;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat4Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat5Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat6Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\GoatAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Goat7Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{
	ComponentDescription _additionalRawMaterial = "Template/RawMaterialGoatMilk.rsc";
	float _additionalCreateInMonths = 0.75;
	ResourceLimit _resourceLimit = Food;
}
