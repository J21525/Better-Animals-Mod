AnimationGroup resource
{
	Animation _animations
	[
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Walk";
			int _startFrame = 10;
			int _endFrame = 42;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle0";
			int _startFrame = 50;
			int _endFrame = 130;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;

			Event _events [	{ int _frameId = 70; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle1";
			int _startFrame = 140;
			int _endFrame = 220;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;

			Event _events [	{ int _frameId = 160; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
		{
			String _meshName = "Models\BA_Chicken1Mesh.rsc"; String _sourceName = "Models\BA_Chicken1.fbx";
			String _name = "Idle2";
			int _startFrame = 230;
			int _endFrame = 310;
			float _rate = 15.0;
			bool _looping = true;
			bool _instanced = true;
			int _maxInstances = 3;

			Event _events [	{ int _frameId = 250; AnimationEvent _event = "Audio/Animal/Chicken.rsc:event"; } ]
		}
	]
}
