AnimationGroup resource
{
	Animation _animations
	[
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Walk";
			int _startFrame = 10;
			int _endFrame = 90;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle0";
			int _startFrame = 150;
			int _endFrame = 630;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = false;
			int _maxInstances = 0;

			Event _events [	{ int _frameId = 180; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle1";
			int _startFrame = 660;
			int _endFrame = 1140;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = false;
			int _maxInstances = 0;

			Event _events [	{ int _frameId = 690; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle2";
			int _startFrame = 1170;
			int _endFrame = 1650;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = false;
			int _maxInstances = 0;

			Event _events [	{ int _frameId = 1200; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
	]
}
