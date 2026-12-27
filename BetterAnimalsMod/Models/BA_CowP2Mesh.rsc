GraphicsMesh resource
{
	String _meshName = "Models\BA_CowP2.fbx";
	float _scale = 0.7;
	int _instanceCount = -1;
	float _maxDepthDraw = 80.0;

	// from closest to farthest: Ultra, High, Mid, Low
	DetailLevel _detailLevel
	[
		{
			float _transitionDistance = 20.0;
			String _subObject = "root";
			ImageBuffer _image = "Models\MaterialInstance\BA_CowP2AO.rsc";
		}
		{
			float _transitionDistance = 40.0;
			String _subObject = "root_high";
			ImageBuffer _image = "Models\MaterialInstance\BA_CowP2AO.rsc";
		}
		{
			float _transitionDistance = 65.0;
			String _subObject = "root_mid";
			ImageBuffer _image = "Models\MaterialInstance\BA_CowP2AO.rsc";
		}
		{
			float _transitionDistance = 10000.0;
			String _subObject = "root_low";
			ImageBuffer _image = "Models\MaterialInstance\BA_CowP2AO.rsc";
		}
	]
}
