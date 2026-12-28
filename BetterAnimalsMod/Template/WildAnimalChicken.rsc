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
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken1Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken2Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken3Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken4Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken5Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken6Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken7Mesh.rsc" ]
		}
		{
			AnimationGroup _animations = "Models\ChickenAnims.rsc";
			GraphicsMesh _mesh [ "Models\BA_Chicken8Mesh.rsc" ]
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
		"Template/RawMaterialRawChicken.rsc"
		"Template/RawMaterialFeathers.rsc"
	]

	int _roamSize = 6;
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
