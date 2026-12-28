// layout of the entity
ComponentDescription resource
{
	// how often to update
	UpdatePriority _updatePriority = Fourth;
	
	// declare types that will be used
	Description _descriptions
	[
		"ui", 
		
		"map",
		"zone",
		"toolbar",
		"createplaced",
		"decal",
		"model",
		"picking",
		"highlight",
		"interact",
		"storage",
		"work",	
		"statusicon",		
		"tracker",	
		"ambientemitter",
		"Template/Common.rsc:fireProduction",
		"particle",

		"statemachine",
		"cleararea",
		"build",
		"workplace",
		"destroy",
		"consumeproduce",
	]
}

AmbientEmitterDescription ambientemitter
{
	bool _addOnCreate = false;
	SoundEffect _soundEffects [ "Audio/Effects/FireEffect.rsc" ]
}

TrackerDescription tracker { }
ClearAreaDescription cleararea { }
StateMachineDescription statemachine { }
ZoneDescription zone { }

DestroyDescription destroy 
{ 
	int _damagedSkin = 1;
	int _damagedDecal = 1;
}

ParticleDescription particle
{
	PointList _pointList = "Models\BA_ButcheryPoints.rsc";

	ParticleAttachment _systems 
	[
		{
			Time _fadeInOutTime = 2.0;
			bool _addOnCreate = false;
			bool _addOnNotify = false;
			Particle _particle = "ParticleSystems\Fire\FireMedium.rsc";
		}
		{
			bool _addOnCreate = false;
			Particle _particle = "ParticleSystems\ChimneySmoke\ChimneySmoke.rsc";
			String _attachNode = "smoke1";
		}
	]
}

StatusIconDescription statusicon
{
	SpriteSheet _spriteSheet = "StatusIcons\BuildingIconSpriteSheet.rsc";
	bool _fixedSize = true;
	float _size = 0.04;
	float _zoffset = 1.33;
}

ToolbarDescription toolbar
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "BuildButchery";

	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Butchery";
	String _stringNameLwr = "ButcheryLwr";
	String _toolTip = "ButcheryTip";

	String _statusStrings
	[
		"CreateOk",
		"CreateBlocked",		
	]

	int _group = 2;
}

CreatePlacedDescription createplaced
{
	PathBits _placeBits = Normal | Obstacle;

	int _width = 8;
	int _height = 7;
	int _footprintRotation = 0;
	
	PathBits _placeBitArray
	[
		Normal | Obstacle,
		Normal | Obstacle | Fast | Faster,
	]
	String _placeBitmap =
		"00000000
		 00000000
		 00000000
		 00000000
		 00000000
		 00000000
		 11111111";

	ComponentDescription _allowAndRemove = "Template/Clear.rsc";
}

MapDescription map
{
	PathType _pathType = Immovable;
	String _pathBitmap =
		"________
		 _######_
		 _######_
		 _######_
		 _######_
		 _######_
		 ........";

	bool _addToOverhead = true;
	Color _mapColor = 0xFF545454;
}

DecalDescription decal
{
	MaterialInstance _materials 
	[ 
		"Models/MaterialInstance/BA_ButcheryFootprintMaterial.rsc" 
		"Models/MaterialInstance/BA_ButcheryFootprintDamageMaterial.rsc" 
	]
	bool _tiled = false;
	float _initialAlpha = 0.5;
	
	float _mapWidth = 512.0;

	DecalLocation _decalLocations
	[
		{
			float _x0 = 0.0;
			float _y0 = 0.0;
			float _x1 = 512.0;
			float _y1 = 448.0;	
		}
	]
}

PickingDescription picking
{
	MaterialInstance _selectMaterial = "Material/SelectionMask/SelectionMask.rsc";
	PickingGroup _meshes
	[
		{ 
			PickingMesh _mesh 
			[ 
				"Models\BA_ButcheryBuild01Picking.rsc",
				"Models\BA_ButcheryBuild02Picking.rsc",
				"Models\BA_ButcheryPicking.rsc"
			] 
		}
	]
}


ModelDescription model
{
	MeshGroup _meshes
	[
		{ 
			GraphicsMesh _mesh 
			[ 
				"Models\BA_ButcheryBuild01Mesh.rsc",
				"Models\BA_ButcheryBuild02Mesh.rsc",
				"Models\BA_ButcheryMesh.rsc"
			] 
		}
	]
	int _displayIndex = 0;
	int _subIndex = 0;	
	bool _randomIndex = false;
}

HighlightDescription highlight
{
	EdgeGroup _meshes
	[
		{ 
			EdgeMesh _mesh 
			[ 
				"Models\BA_ButcheryBuild01Mesh.rsc:edge",
				"Models\BA_ButcheryBuild02Mesh.rsc:edge",
				"Models\BA_ButcheryMesh.rsc:edge"
			]
		}
	]

	// materials for drawing selection with no mesh
	MaterialInstance _maskMaterial = "Material/SelectionMask/SelectionMask.rsc";
	MaterialInstance _edgeMaterial = "Material/SelectionEdge/SelectionEdge.rsc";
}

InteractDescription interact
{
	PointList _pointList = "Models\BA_ButcheryPoints.rsc";
}

StorageDescription storage
{
	RawMaterialFlags _storageFlags = Edible | Fuel | Custom0;
	bool _areaBasedLimit = false;
	bool _available = false;
	int _volumeLimit = 1000;
}

WorkDescription work
{
	int _defaultWorkers = 1;

	bool _allowCountChange = true;
	int _minWorkerCount = 1;
	int _maxWorkerCount = 2;
}

WorkPlaceDescription workplace
{
	Profession _profession = "Profession/Profession.rsc:butcher";
	Profession _pickupProfession = "Profession/Profession.rsc:butcher";
}

BuildDescription build
{
	int _workRequired = 60;

	BuildRequirement _buildRequirement
	[
		{
			ComponentDescription _rawMaterial = "Template/RawMaterialWood.rsc";
			int _count = 32;
		}
		{
			ComponentDescription _rawMaterial = "Template/RawMaterialStone.rsc";
			int _count = 32;
		}
		{
			ComponentDescription _rawMaterial = "Template/RawMaterialIron.rsc";
			int _count = 8;
		}
	]
}

ConsumeProduceDescription consumeproduce
{
	Product _products
	[
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedChicken.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawChicken.rsc";
					int _count = 40;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe0";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedDuck.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDuck.rsc";
					int _count = 40;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe1";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedTurkey.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawTurkey.rsc";
					int _count = 40;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe2";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedGuineaPig.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawGuineaPig.rsc";
					int _count = 40;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe3";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedRabbit.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawRabbit.rsc";
					int _count = 40;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe4";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedGoat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawGoat.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe5";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedSheep.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawSheep.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe6";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedLlama.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawLlama.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe7";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedPig.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawPig.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe8";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedDonkey.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDonkey.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe9";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedHorse.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawHorse.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe10";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedCow.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawCow.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe11";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedDeer.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDeer.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe12";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedBear.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawBear.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe13";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedBison.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawBison.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe14";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedFox.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawFox.rsc";
					int _count = 40;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe15";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialPreparedWolf.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawWolf.rsc";
					int _count = 100;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe16";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialSausage.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawPig.rsc";
					int _count = 50;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe17";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialSausage.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDonkey.rsc";
					int _count = 50;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe18";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialSausage.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawHorse.rsc";
					int _count = 50;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe19";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawCow.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe20";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawSheep.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe21";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawGoat.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe22";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDonkey.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe23";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawHorse.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe24";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawBison.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe25";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialCuredMeat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawBear.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe26";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialSmokedHam.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawPig.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe27";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialRoastChicken.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawChicken.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 2;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe28";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialDuckConfit.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDuck.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 2;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe29";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialRoastTurkey.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawTurkey.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 2;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe30";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialRabbitStew.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawRabbit.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialRoot.rsc";
					int _count = 20;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe31";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialSkewers.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawGuineaPig.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFirewood.rsc";
					int _count = 2;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe32";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialJerky.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawDeer.rsc";
					int _count = 50;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe33";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialJerky.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawLlama.rsc";
					int _count = 50;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe34";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialJerky.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawBison.rsc";
					int _count = 50;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe35";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialMeatPie.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawGoat.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialWheat.rsc";
					int _count = 20;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe36";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialMeatPie.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawChicken.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialWheat.rsc";
					int _count = 20;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe37";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialBeefStew.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawCow.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialPotato.rsc";
					int _count = 20;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe38";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialMuttonStew.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawSheep.rsc";
					int _count = 60;
				}
				{
					ComponentDescription _material = "Template/RawMaterialCabbage.rsc";
					int _count = 20;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe39";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialHunterStew.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawWolf.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialMushroom.rsc";
					int _count = 10;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe40";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialHunterStew.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawFox.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialMushroom.rsc";
					int _count = 10;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe41";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialHunterStew.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRawBear.rsc";
					int _count = 40;
				}
				{
					ComponentDescription _material = "Template/RawMaterialMushroom.rsc";
					int _count = 10;
				}
			]
			ResourceLimit _resourceLimit = Food;
			String _requirements = "ButcheryRecipe42";
		}
	]
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	int _workRequired = 8;
	float _workTime = 4.0;
}

UIDescription ui
{
	int _displayPage = 0;	// set to 1 for tab layout
	Dialog _dialog = "Dialog/StandardDialog.rsc:entity";

	ElementController _controllers
	[
		{
			ObjectType _type = ControlUI;
			ElementDescription _element = "enableButcheryWorkButton"; 
			String _insertAt = "userButton0";
			DialogControllerConfig _config = "workButtonConfig";	
		}
		{ 
			ObjectType _type = StorageUI; 
			ElementDescription _element = "inventoryTab"; 
			String _insertAt = "userButton1"; 
		}
		{ 
			ObjectType _type = ProductionUI; 
			ElementDescription _element = "Dialog/Production.rsc:production4"; 
			String _insertAt = "pageUser"; 
		}
		{ 
			ObjectType _type = PageToggleUI; 
			ElementDescription _element = "Dialog/Production.rsc:checkProduction"; 
			String _insertAt = "userTitle0"; 
		}
		{ 
			ObjectType _type = WorkPlaceUI; 
			ElementDescription _element = "Dialog/Work.rsc:workPlace"; 
			String _insertAt = "userTitle1"; 
		}
		{
			ObjectType _type = StatusIconUI;
			ElementDescription _element = "Dialog/Building.rsc:icons";
			String _insertAt = "userTitle2";
		}
		{
			ObjectType _type = ResourceLimitUI;
			ElementDescription _element = "resourceLimit"; 
			String _insertAt = "userButton1";
			DialogControllerConfig _config = "resourceLimitConfig";	
		}
		{
			ObjectType _type = ConsumeProduceUI;
			ElementDescription _element = "Dialog/ConsumeProduce.rsc"; 
			String _insertAt = "userGroup0";
		}
		{ 
			ObjectType _type = BuildUI; 
			ElementDescription _element = "Dialog/Build.rsc:build"; 
			String _insertAt = "pageBuild"; 
		}
		{ 
			ObjectType _type = DestroyUI; 
			ElementDescription _element = "Dialog/Destroy.rsc:destroy"; 
			String _insertAt = "pageDestroy"; 
		}
	]
}

ControlUIConfig workButtonConfig
{
	ObjectType _type = ConsumeProduceComponent;
	int _controlId = 0;
}

CheckDescription enableButcheryWorkButton : "Dialog/Work.rsc:enableWorkCheck"
{
	ElementDescription _content = "labelButcheryWorkUncheck";	
	ElementDescription _check = "labelButcheryWorkCheck";	
}

LabelDescription labelButcheryWorkCheck : "Dialog/Work.rsc:labelEnableWork"
{
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	String _spriteName = "ButcheryWork";	
}

LabelDescription labelButcheryWorkUncheck : "labelButcheryWorkCheck"
{
	Color _color = 0xFF2E2B28;
}

TabDescription inventoryTab : "Template/ToolMaker.rsc:inventoryTab"
{
}

ResourceLimitUIConfig resourceLimitConfig
{
	ResourceLimit _resourceLimit = Food;
}

RibbonDescription resourceLimit
{
	Alignment _alignment = TopRight;
	bool vertical = false;
	int _topPad = 8;
	int _cellPad = 8;

	ElementDescription _elements
	[
		"labelLimit",
		"editLimit",
	]

	Dialog _toolTipDialog = "Dialog/ToolTip.rsc";
	StringTable _toolTipStringTable = "Dialog/StringTable.rsc:gameDialogs";
	String _toolTipText = "FoodLimitTip";
}

LabelDescription labelLimit
{
	Alignment _alignment = MidLeft;

	Font _font = "Font\FontSmall.rsc";
	int _imageWidth = 20;
	int _imageHeight = 20;
	int _spacing = 4;
	LabelPosition _labelPosition = TextRight;
	Alignment _textAlignment = MidLeft;

	StringTable _stringTable = "Dialog/StringTable.rsc:gameDialogs";
	String _text = "FoodLimit";
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "Potato";
}

SpinnerDescription editLimit : "Dialog/SharedElements.rsc:spinnerSmall6"
{
	int _increment = 100;
	ElementDescription _border = "Dialog/SharedElements.rsc:flatButtonEnabledBorder";
}
