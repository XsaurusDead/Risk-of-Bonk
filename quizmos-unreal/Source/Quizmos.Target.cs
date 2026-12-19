using UnrealBuildTool;

public class QuizmosTarget : TargetRules
{
	public QuizmosTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Quizmos");
	}
}
