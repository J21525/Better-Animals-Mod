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
	String _name = "Wild Sheep Population";

	// size of grid
	int _cellSize = 8;
	int _largeCellSize = 192;

	// pathing info
	PathBits _allowedPathing = Normal | Obstacle;
	PathBits _disallowedPathing = Immovable | Unusable | Occasional | Fast | Faster | Water | DeepWater | Bridge | Tunnel;
	bool _disallowZoneEntities = true;

	// population
	int _maxPopulationPerCell = 1;
	int _populationIncreasePerMonth = 1;
	int _populationDecreasePerHarvest = 1;

	// if true, cell max array will be updated
	bool _updateCells = true;

	// type of herd that is displayed, if any
	ComponentDescription _herd = "sheepHerd";
}

ComponentDescription sheepHerd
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
	ComponentDescription _animalType = "Template\WildAnimalSheep.rsc";
	int _maxAnimals = 5;
	int _minAnimals = 3;
	float _timeInAreaMonths = 2.5;
	float _timeInAreaTolerance = 0.75;
	int _grazeAreaSize = 8;
	float _reproduceTimeInMonths = 12.0;
}
