Toolbar butchery
{
	Toolbar _parent = "Game\Toolbar.rsc:food";
	int _sortPriority = 700;

	Action _action = Tool;
	ComponentDescription _tool = "Template/Butchery.rsc";

	bool _autoHotKey = true;
}

Toolbar tannery
{
	Toolbar _parent = "Game\Toolbar.rsc:resources";
	int _sortPriority = 550;

	Action _action = Tool;
	ComponentDescription _tool = "Template/Tannery.rsc";

	bool _autoHotKey = true;
}
