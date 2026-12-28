AnimationGroup resource
{
	Animation _animations
	[
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Walk";
			int _startFrame = 10;
			int _endFrame = 74;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle0";
			int _startFrame = 120;
			int _endFrame = 336;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;

			Event _events [	{ int _frameId = 150; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle1";
			int _startFrame = 350;
			int _endFrame = 590;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;

			Event _events [	{ int _frameId = 380; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle2";
			int _startFrame = 604;
			int _endFrame = 820;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;

			Event _events [	{ int _frameId = 634; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
	]
}
