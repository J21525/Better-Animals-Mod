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


AnimalDescription animal
{
	ComponentDescription _rawMaterial
	[
		"Template/RawMaterialRawSheep.rsc"
		"Template/RawMaterialSheepSkin.rsc"
	]

	int _roamSize = 10;
	int _requiredArea = 4;
	
	float _maxAge = 3.0;
	float _maxAgeTolerance = 0.5;
	float _ageForOffspring = 1.0;
	float _offspringTerm = 10.0;
	float _offsprintTermTolerance = 0.0;
	
	bool _randomIdleHeading = false;	
	float _idleTime = 16.0;
}

CharacterDescription character
{
	float _headingOffset = 90.0;
	float _turnFilter = 0.97;
	float _defaultAnimationBlendTime = 1.2;
	float _minHeight = -1.2;
}
