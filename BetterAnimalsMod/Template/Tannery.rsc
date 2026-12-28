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
	PointList _pointList = "Models\BA_TanneryPoints.rsc";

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
	String _spriteName = "BuildTannery";

	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	String _stringName = "Tannery";
	String _stringNameLwr = "TanneryLwr";
	String _toolTip = "TanneryTip";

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

	int _width = 7;
	int _height = 6;
	int _footprintRotation = 0;
	
	PathBits _placeBitArray
	[
		Normal | Obstacle,
		Normal | Obstacle | Fast | Faster,
	]
	String _placeBitmap =
		"0000000
		 0000000
		 0000000
		 0000000
		 0000000
		 1111111";

	ComponentDescription _allowAndRemove = "Template/Clear.rsc";
}

MapDescription map
{
	PathType _pathType = Immovable;
	String _pathBitmap =
		"_______
		 _#####_
		 _#####_
		 _#####_
		 _#####_
		 .......";

	bool _addToOverhead = true;
	Color _mapColor = 0xFF545454;
}

DecalDescription decal
{
	MaterialInstance _materials 
	[ 
		"Models/MaterialInstance/BA_TanneryFootprintMaterial.rsc" 
		"Models/MaterialInstance/BA_TanneryFootprintDamageMaterial.rsc" 
	]
	bool _tiled = false;
	float _initialAlpha = 0.5;
	
	float _mapWidth = 512.0;

	DecalLocation _decalLocations
	[
		{
			float _x0 = 0.0;
			float _y0 = 0.0;
			float _x1 = 448.0;
			float _y1 = 384.0;	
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
				"Models\BA_TanneryBuild01Picking.rsc",
				"Models\BA_TanneryBuild02Picking.rsc",
				"Models\BA_TanneryPicking.rsc"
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
				"Models\BA_TanneryBuild01Mesh.rsc",
				"Models\BA_TanneryBuild02Mesh.rsc",
				"Models\BA_TanneryMesh.rsc"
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
				"Models\BA_TanneryBuild01Mesh.rsc:edge",
				"Models\BA_TanneryBuild02Mesh.rsc:edge",
				"Models\BA_TanneryMesh.rsc:edge"
			]
		}
	]

	// materials for drawing selection with no mesh
	MaterialInstance _maskMaterial = "Material/SelectionMask/SelectionMask.rsc";
	MaterialInstance _edgeMaterial = "Material/SelectionEdge/SelectionEdge.rsc";
}

InteractDescription interact
{
	PointList _pointList = "Models\BA_TanneryPoints.rsc";
}

StorageDescription storage
{
	RawMaterialFlags _storageFlags = Textile | Custom1;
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
	Profession _profession = "Profession/Profession.rsc:tanner";
	Profession _pickupProfession = "Profession/Profession.rsc:tanner";
}

BuildDescription build
{
	int _workRequired = 70;

	BuildRequirement _buildRequirement
	[
		{
			ComponentDescription _rawMaterial = "Template/RawMaterialWood.rsc";
			int _count = 40;
		}
		{
			ComponentDescription _rawMaterial = "Template/RawMaterialStone.rsc";
			int _count = 40;
		}
		{
			ComponentDescription _rawMaterial = "Template/RawMaterialIron.rsc";
			int _count = 12;
		}
	]
}

ConsumeProduceDescription consumeproduce
{
	Product _products
	[
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialCowSkin.rsc";
					int _count = 4;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe0";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialRabbitSkin.rsc";
					int _count = 12;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe1";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialGoatSkin.rsc";
					int _count = 6;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe2";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialSheepSkin.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe3";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialLlamaSkin.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe4";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialPigSkin.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe5";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialDonkeySkin.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe6";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialHorseSkin.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe7";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialDeerSkin.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe8";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialBearSkin.rsc";
					int _count = 3;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe9";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialBisonSkin.rsc";
					int _count = 3;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe10";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialFoxSkin.rsc";
					int _count = 8;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe11";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialLeather.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialWolfSkin.rsc";
					int _count = 6;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe12";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialWool.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialLlamaWool.rsc";
					int _count = 5;
				}
			]
			ResourceLimit _resourceLimit = Textile;
			String _requirements = "TanneryRecipe13";
		}
		{
			ComponentDescription _produceMaterial = "Template/RawMaterialWinterCoat.rsc";
			ConsumeRawMaterial _consumeMaterials
			[
				{
					ComponentDescription _material = "Template/RawMaterialLeather.rsc";
					int _count = 2;
				}
				{
					ComponentDescription _material = "Template/RawMaterialFeathers.rsc";
					int _count = 6;
				}
			]
			ResourceLimit _resourceLimit = Clothing;
			String _requirements = "TanneryRecipe14";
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
			ElementDescription _element = "enableTanneryWorkButton"; 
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

CheckDescription enableTanneryWorkButton
{
	ElementDescription _enabledBorder = "commonButtonEnabled";
	ElementDescription _disabledBorder = "commonButtonDisabled";
	ElementDescription _highlightedBorder = "commonButtonHighlight";
	ElementDescription _pressedBorder = "commonButtonPressed";
	Color _enabledColor = 0xFF2E2B28;
	Color _disabledColor = 0xFF2E2B28;
	Color _highlightedColor = 0xFF2E2B28;
	Color _pressedColor = 0xFF2E2B28;
	ElementDescription _check = "labelTanneryWorkCheck";
	ElementDescription _content = "labelTanneryWorkUncheck";
	int _topPad = 4;
	Dialog _toolTipDialog = "Dialog/ToolTip.rsc";
	StringTable _toolTipStringTable = "Dialog/StringTable.rsc:gameDialogs";
	String _toolTipText = "EnableWorkTip";
}

LabelDescription labelTanneryWorkCheck
{
	int _topPad = 4;
	int _leftPad = 4;
	int _rightPad = 4;
	int _bottomPad = 4;
	int _minWidth = 61;
	int _minHeight = 61;
	Alignment _alignment = MidCenter;
	Font _font = "Font/FontSmall.rsc";
	StringTable _stringTable = "Dialog/StringTable.rsc:gameDialogs";
	String _text = "EnableWork";
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";
	int _spacing = 2;
	LabelPosition _labelPosition = TextBottom;
	Alignment _textAlignment = MidCenter;
	String _spriteName = "TanneryWork";
}

LabelDescription labelTanneryWorkUncheck : "labelTanneryWorkCheck"
{
	Color _color = 0xFF2E2B28;
}

TabDescription inventoryTab
{
	int _topPad = 4;
	ElementDescription _outerBorderTop = "Dialog/SharedElements.rsc:tabBorderTop";
	ElementDescription _outerBorderBottom = "Dialog/SharedElements.rsc:tabBorderBottom";
	ElementDescription _innerBorder = "Dialog/SharedElements.rsc:raisedBorder";
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _connectStart = "TabStart";
	String _connectMid = "TabMid";
	String _connectEnd = "TabEnd";
	int _elementPad = 4;
	Tab _tabs
	[
		{ 
			ElementDescription _button = "Dialog/Storage.rsc:buttonTabStorage";	
			ElementDescription _content = "Dialog/Storage.rsc:storageTiny";
		}
	]
}

ResourceLimitUIConfig resourceLimitConfig
{
	ResourceLimit _resourceLimit = Textile;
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
	String _toolTipText = "TextileLimitTip";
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
	String _text = "TextileLimit";
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "Leather";
}

SpinnerDescription editLimit
{
	ElementDescription _edit = "spinnerEditSmall6";
	ElementDescription _buttonUp = "spinnerButtonUpSmall";
	ElementDescription _buttonDown = "spinnerButtonDownSmall";
	int _increment = 100;
	ElementDescription _border = "Dialog/SharedElements.rsc:flatButtonEnabledBorder";
}

NumberEditDescription spinnerEditSmall6
{
	ElementDescription _border = "Dialog/SharedElements.rsc:sunkenBorder";
	int _minWidth = 42;
	int _rightPad = 2;
	int _leftPad = 2;
	Font _font = "Font/FontSmall.rsc";
	int _initialValue = 0;
	int _maxLength = 6;
	int _minValue = 0;
	int _maxValue = 999999;
	bool _allowNegative = false;
}

ButtonDescription spinnerButtonUpSmall
{
	ElementDescription _enabledBorder = "buttonEnabledBorder";
	ElementDescription _disabledBorder = "buttonDisabledBorder";
	ElementDescription _highlightedBorder = "buttonHighlightBorder";
	ElementDescription _pressedBorder = "buttonPressedBorder";
	Color _enabledColor = 0xFFC0C0C0;
	Color _disabledColor = 0xFF2E2B28;
	Color _highlightedColor = 0xFFFFFFFF;
	Color _pressedColor = 0xFF716A63;
	ElementDescription _content = "spinnerImageUpSmall";
}

BorderDescription buttonEnabledBorder
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftEn";
	String _upperCenter = "ButtonUpperCenterEn";
	String _upperRight = "ButtonUpperRightEn";
	String _midLeft = "ButtonMidLeftEn";
	String _midCenter = "ButtonMidCenterEn";
	String _midRight = "ButtonMidRightEn";
	String _lowerLeft = "ButtonLowerLeftEn";
	String _lowerCenter = "ButtonLowerCenterEn";
	String _lowerRight = "ButtonLowerRightEn";
}

BorderDescription buttonDisabledBorder
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftDi";
	String _upperCenter = "ButtonUpperCenterDi";
	String _upperRight = "ButtonUpperRightDi";
	String _midLeft = "ButtonMidLeftDi";
	String _midCenter = "ButtonMidCenterDi";
	String _midRight = "ButtonMidRightDi";
	String _lowerLeft = "ButtonLowerLeftDi";
	String _lowerCenter = "ButtonLowerCenterDi";
	String _lowerRight = "ButtonLowerRightDi";
}

BorderDescription buttonHighlightBorder
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftHi";
	String _upperCenter = "ButtonUpperCenterHi";
	String _upperRight = "ButtonUpperRightHi";
	String _midLeft = "ButtonMidLeftHi";
	String _midCenter = "ButtonMidCenterHi";
	String _midRight = "ButtonMidRightHi";
	String _lowerLeft = "ButtonLowerLeftHi";
	String _lowerCenter = "ButtonLowerCenterHi";
	String _lowerRight = "ButtonLowerRightHi";
}

BorderDescription buttonPressedBorder
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftPr";
	String _upperCenter = "ButtonUpperCenterPr";
	String _upperRight = "ButtonUpperRightPr";
	String _midLeft = "ButtonMidLeftPr";
	String _midCenter = "ButtonMidCenterPr";
	String _midRight = "ButtonMidRightPr";
	String _lowerLeft = "ButtonLowerLeftPr";
	String _lowerCenter = "ButtonLowerCenterPr";
	String _lowerRight = "ButtonLowerRightPr";
}

ImageDescription spinnerImageUpSmall
{
	int _bottomPad = 1;
	int _leftPad = 1;
	int _rightPad = 1;
	int _topPad = 1;
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "ArrowUpSmall";
}

ButtonDescription spinnerButtonDownSmall
{
	ElementDescription _enabledBorder = "buttonEnabledBorder";
	ElementDescription _disabledBorder = "buttonDisabledBorder";
	ElementDescription _highlightedBorder = "buttonHighlightBorder";
	ElementDescription _pressedBorder = "buttonPressedBorder";
	Color _enabledColor = 0xFFC0C0C0;
	Color _disabledColor = 0xFF2E2B28;
	Color _highlightedColor = 0xFFFFFFFF;
	Color _pressedColor = 0xFF716A63;
	ElementDescription _content = "spinnerImageDownSmall";
}

ImageDescription spinnerImageDownSmall
{
	int _bottomPad = 1;
	int _leftPad = 1;
	int _rightPad = 1;
	int _topPad = 1;
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "ArrowDownSmall";
}

GroupDescription commonButtonEnabled
{
	ElementDescription _elements
	[
		"sunkenBorder",
		"buttonEnabledBorderPad"
	]
}

BorderDescription sunkenBorder
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "SunkenUpperLeft";
	String _upperCenter = "SunkenUpperCenter";
	String _upperRight = "SunkenUpperRight";
	String _midLeft = "SunkenMidLeft";
	String _midCenter = "SunkenMidCenter";
	String _midRight = "SunkenMidRight";
	String _lowerLeft = "SunkenLowerLeft";
	String _lowerCenter = "SunkenLowerCenter";
	String _lowerRight = "SunkenLowerRight";
}

BorderDescription buttonEnabledBorderPad
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftEn";
	String _upperCenter = "ButtonUpperCenterEn";
	String _upperRight = "ButtonUpperRightEn";
	String _midLeft = "ButtonMidLeftEn";
	String _midCenter = "ButtonMidCenterEn";
	String _midRight = "ButtonMidRightEn";
	String _lowerLeft = "ButtonLowerLeftEn";
	String _lowerCenter = "ButtonLowerCenterEn";
	String _lowerRight = "ButtonLowerRightEn";
	int _leftPad = 3;
	int _rightPad = 3;
	int _topPad = 3;
	int _bottomPad = 3;
}

GroupDescription commonButtonDisabled
{
	ElementDescription _elements
	[
		"sunkenBorder",
		"buttonDisabledBorderPad"
	]
}

BorderDescription buttonDisabledBorderPad
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftDi";
	String _upperCenter = "ButtonUpperCenterDi";
	String _upperRight = "ButtonUpperRightDi";
	String _midLeft = "ButtonMidLeftDi";
	String _midCenter = "ButtonMidCenterDi";
	String _midRight = "ButtonMidRightDi";
	String _lowerLeft = "ButtonLowerLeftDi";
	String _lowerCenter = "ButtonLowerCenterDi";
	String _lowerRight = "ButtonLowerRightDi";
	int _leftPad = 3;
	int _rightPad = 3;
	int _topPad = 3;
	int _bottomPad = 3;
}

GroupDescription commonButtonHighlight
{
	ElementDescription _elements
	[
		"sunkenBorder",
		"buttonHighlightBorderPad"
	]
}

BorderDescription buttonHighlightBorderPad
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftHi";
	String _upperCenter = "ButtonUpperCenterHi";
	String _upperRight = "ButtonUpperRightHi";
	String _midLeft = "ButtonMidLeftHi";
	String _midCenter = "ButtonMidCenterHi";
	String _midRight = "ButtonMidRightHi";
	String _lowerLeft = "ButtonLowerLeftHi";
	String _lowerCenter = "ButtonLowerCenterHi";
	String _lowerRight = "ButtonLowerRightHi";
	int _leftPad = 3;
	int _rightPad = 3;
	int _topPad = 3;
	int _bottomPad = 3;
}

GroupDescription commonButtonPressed
{
	ElementDescription _elements
	[
		"sunkenBorder",
		"buttonPressedBorderPad"
	]
}

BorderDescription buttonPressedBorderPad
{
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _upperLeft = "ButtonUpperLeftPr";
	String _upperCenter = "ButtonUpperCenterPr";
	String _upperRight = "ButtonUpperRightPr";
	String _midLeft = "ButtonMidLeftPr";
	String _midCenter = "ButtonMidCenterPr";
	String _midRight = "ButtonMidRightPr";
	String _lowerLeft = "ButtonLowerLeftPr";
	String _lowerCenter = "ButtonLowerCenterPr";
	String _lowerRight = "ButtonLowerRightPr";
	int _leftPad = 3;
	int _rightPad = 3;
	int _topPad = 3;
	int _bottomPad = 3;
}

ImageDescription checkSimpleChecked
{
	int _topPad = 5;
	int _leftPad = 5;
	int _rightPad = 5;
	int _bottomPad = 5;
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "SimpleCheck";
}

ImageDescription checkSimpleUnchecked
{
	int _topPad = 5;
	int _leftPad = 5;
	int _rightPad = 5;
	int _bottomPad = 5;
	SpriteSheet _spriteSheet = "Dialog/SpriteSheet.rsc";
	String _spriteName = "SimpleCheck";
	Color _color = 0xFF2E2B28;
}
