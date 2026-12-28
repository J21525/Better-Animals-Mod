PackageFile farmAnimals
{
	String _name = "Farm Animals";
	String _author = "Josue Garcia";
	String _description = "New livestock and wild herds, raw meats and skins, a butchery and a textile treatment workshop.";
	String _icon = "icon.png";
	String _preview = "preview.jpg";
	int _userVersion = 8;

	// all files in resource directory
	String _includeList
	[
		"*"	
	]
	
	// exclude package files, mod files, file used for building packages
	String _excludeList
	[
		"Package_*.crs"
		"*.pkg"
		"*.pkm"
	]
}
