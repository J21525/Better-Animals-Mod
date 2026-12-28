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
	float _turnFilter = 0.97;
	float _defaultAnimationBlendTime = 1.2;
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
		"Template/RawMaterialRawRabbit.rsc"
		"Template/RawMaterialRabbitSkin.rsc"
		"Template/RawMaterialRawRabbit.rsc"
		"Template/RawMaterialRabbitSkin.rsc"
	]
	
	int _roamSize = 4;
	int _requiredArea = 6;
	
	float _maxAge = 3.5;
	float _maxAgeTolerance = 0.25;
	float _ageForOffspring = 0.3;
	float _offspringTerm = 0.2;
	float _offsprintTermTolerance = 0.20;
}

ModelDescription model
{
	// one group per variant: _randomIndex picks a group, not a mesh inside a group
	MeshGroup _meshes
	[
		{
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Rabbit1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Rabbit2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Rabbit3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Rabbit4Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Rabbit5Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\RabbitAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Rabbit6Mesh.rsc" ]
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;
	bool _randomIndex = true;
}

LivestockDescription livestock
{

}
