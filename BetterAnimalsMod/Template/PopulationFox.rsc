// layout of the entity
ComponentDescription resource
{
	// how often to update
	UpdatePriority _updatePriority = Third;
	
	// declare types that will be used
	Description _descriptions
	[
		"population",
	]
}

PopulationDescription population
{
	String _name = "Fox Population";

	// size of grid
	int _cellSize = 8;
	int _largeCellSize = 64;

	// pathing info
	PathBits _allowedPathing = Fast | Faster | Normal;
	PathBits _disallowedPathing = Immovable | Unusable | Occasional | Obstacle;
	bool _disallowZoneEntities = true;

	// population
	int _maxPopulationPerCell = 1;
	int _populationIncreasePerMonth = 1;
	int _populationDecreasePerHarvest = 1;

	// if true, cell max array will be updated
	bool _updateCells = true;

	// type of herd that is displayed, if any
	ComponentDescription _herd = "foxHerd";
}

ComponentDescription foxHerd
{
	// how often to update
	UpdatePriority _updatePriority = Fifth;
	
	// declare types that will be used
	Description _descriptions
	[
		"herd",
	]
}

HerdDescription herd
{
	ComponentDescription _animalType = "Template\WildAnimalFox.rsc";
	int _maxAnimals = 3;
	int _minAnimals = 1;
	float _timeInAreaMonths = 0.5;
	float _timeInAreaTolerance = 0.75;
	int _grazeAreaSize = 10;
	float _reproduceTimeInMonths = 10.0;
}
