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
	String _spriteName = "LlamasSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Llamas";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 800;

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
	String _spriteName = "Llama";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Llamas";
	SelectGroup _group = Livestock;
}

AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialRawLlama.rsc"
		"Template/RawMaterialLlamaSkin.rsc"
		"Template/RawMaterialRawLlama.rsc"
		"Template/RawMaterialLlamaSkin.rsc"
		"Template/RawMaterialLlamaWool.rsc"
		"Template/RawMaterialLlamaWool.rsc"
	]
	
	int _roamSize = 6;
	int _requiredArea = 16;
	
	float _maxAge = 9.0;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 1.0;
	float _offspringTerm = 0.8;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\LlamaAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Llama1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\LlamaAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Llama2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\LlamaAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Llama3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\LlamaAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Llama4Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{
	ComponentDescription _additionalRawMaterial = "Template/RawMaterialLlamaMilk.rsc";
	float _additionalCreateInMonths = 0.75;
	ResourceLimit _resourceLimit = Food;
}
