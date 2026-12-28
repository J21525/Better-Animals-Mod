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
	String _spriteName = "PreparedGuineaPigSmall";
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "PreparedGuineaPig";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = 2;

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
		{ GraphicsMesh _mesh [ "Models\Resources\ChickenMesh.rsc" ] }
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
	String _name = "PreparedGuineaPig";
		
	int _lowCreateCount = 48;
	int _highCreateCount = 56;
	int _weight = 1;
	int _createChance = 1;

	RawMaterialFlags _flags = Edible | Protein;

	float _carryScale = 0.5;
}
