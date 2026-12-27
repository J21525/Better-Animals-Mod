GraphicsMesh resource
{
	String _meshName = "Models\BA_Pig3.fbx";
	float _scale = 0.65;
	int _instanceCount = -1;
	float _maxDepthDraw = 80.0;

	DetailLevel _detailLevel
	[
		{
			float _transitionDistance = 10000.0;
			String _subObject = "root";
			ImageBuffer _image = "Models\MaterialInstance\BA_Pig3AO.rsc";
		}
	]
}
