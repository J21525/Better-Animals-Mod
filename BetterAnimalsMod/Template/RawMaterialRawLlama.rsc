// layout of the entity
ComponentDescription resource
{
	// how often to update
	UpdatePriority _updatePriority = Fourth;
	
	// declare types that will be used
	Description _descriptions
	[
		"value",
		"map",
		"model",
		"work",
		"rawmaterial",
	]
}

ValueDescription value
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "RawLlamaSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "RawLlama";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 1;

	// how much is sold in a single sale
	int _stackCount = 500;
}

MapDescription map
{
	PathType _pathType = Obstacle;
	bool _addOnCreate = true;
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{ GraphicsMesh _mesh [ "Models\Resources\MuttonMesh.rsc" ] }
	]

	int _displayIndex = 0;
	int _subIndex = 0;	
	bool _randomIndex = false;
}

WorkDescription work
{
	int _defaultWorkers = 1;
}

RawMaterialDescription rawmaterial
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _name = "RawLlama";
		
	int _lowCreateCount = 70;
	int _highCreateCount = 85;
	int _weight = 1;
	int _createChance = 1;

	RawMaterialFlags _flags = Custom0;

	float _carryScale = 0.5;
}
