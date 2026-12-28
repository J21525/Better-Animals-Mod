GraphicsMesh resource
{
	String _meshName = "Models\BA_Chicken3.fbx";
	float _scale = 0.9;
	int _instanceCount = -1;
	float _maxDepthDraw = 80.0;

	// from closest to farthest: Ultra, High, Mid
	DetailLevel _detailLevel
	[
		{
			float _transitionDistance = 20.0;
			String _subObject = "root";
			ImageBuffer _image = "Models\MaterialInstance\BA_Chicken3AO.rsc";
		}
		{
			float _transitionDistance = 45.0;
			String _subObject = "root_high";
			ImageBuffer _image = "Models\MaterialInstance\BA_Chicken3AO.rsc";
		}
		{
			float _transitionDistance = 10000.0;
			String _subObject = "root_mid";
			ImageBuffer _image = "Models\MaterialInstance\BA_Chicken3AO.rsc";
		}
	]
}
