// layout of the entity
ComponentDescription resource
{
	// how often to update
	UpdatePriority _updatePriority = Fifth;
	
	// declare types that will be used
	Description _descriptions
	[
		"model",
		"character",		
		"animal",
		"wildanimal"
	]
}

WildAnimalDescription wildanimal
{
}

ModelDescription model
{
	MeshGroup _meshes
	[
		{ 
			AnimationGroup _animations = "Models\Animals\Sheep\SheepAnims.rsc";
			GraphicsMesh _mesh 
			[ 
				"Models\Animals\Sheep\SheepMesh.rsc" 
			] 
		}
	]

	int _displayIndex = 0;
	int _subIndex = 0;	
	bool _randomIndex = false;
}


AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialMutton.rsc"
		"Template/RawMaterialLeather.rsc"
	]

	int _roamSize = 10;
	int _requiredArea = 4;
	
	float _maxAge = 3.0;
	float _maxAgeTolerance = 0.5;
	float _ageForOffspring = 1.0;
	float _offspringTerm = 10.0;
	float _offsprintTermTolerance = 0.0;
	
	bool _randomIdleHeading = false;	
	float _idleTime = 8.0;
}

CharacterDescription character
{
	float _headingOffset = 180.0;
	float _turnFilter = 0.97;
	float _defaultAnimationBlendTime = 0.33;
	float _minHeight = -1.2;
}
