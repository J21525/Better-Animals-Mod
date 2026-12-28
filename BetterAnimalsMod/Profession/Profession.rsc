Profession butcher
{
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";

	String _text = "ProfessionButcher";
	String _toolTipText = "ProfessionButcherTip";
	String _deathText = "ProfessionButcherDeath";

	int _sortPriority = 660;
	bool _transient = false;

	RandomSelection _deathSelector
	{
		float _years = 50;
		float _population = 100;
	}
}

Profession tanner
{
	StringTable _stringTable = "UI/AnimalStringTable.rsc";
	SpriteSheet _spriteSheet = "UI/AnimalSpriteSheet.rsc";

	String _text = "ProfessionTanner";
	String _toolTipText = "ProfessionTannerTip";
	String _deathText = "ProfessionTannerDeath";

	int _sortPriority = 1290;
	bool _transient = false;

	RandomSelection _deathSelector
	{
		float _years = 50;
		float _population = 100;
	}
}
