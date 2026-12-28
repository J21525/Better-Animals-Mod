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
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "SheepsSmall";
	StringTable _stringTable = "Dialog/StringTable.rsc:rawMaterial";
	String _stringName = "Sheeps";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 600;

	// how much is sold in a single sale
	int _stackCount = 8;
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
	SpriteSheet _spriteSheet = "Dialog\SpriteSheet.rsc";
	String _spriteName = "LivestockSheep";
	StringTable _stringTable = "Dialog/StringTable.rsc:rawMaterial";
	String _stringName = "Sheeps";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial 
	[
		"Template/RawMaterialMutton.rsc"
	]
	
	int _roamSize = 5;
	int _requiredArea = 16;
	
	float _maxAge = 6.0;
	float _maxAgeTolerance = 1.0;
	float _ageForOffspring = 0.8;
	float _offspringTerm = 0.6;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\SheepAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Sheep1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\SheepAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Sheep2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\SheepAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Sheep3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\SheepAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Sheep4Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\SheepAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Sheep5Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\SheepAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Sheep6Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock 
{ 
	ComponentDescription _additionalRawMaterial = "Template\RawMaterialWool.rsc";
	float _additionalCreateInMonths = 3.0;

	// this should probably be Textile, but is being left as food so the base game
	// is unchanged. Modders will definately want to change this...
	ResourceLimit _resourceLimit = Food; 
}
