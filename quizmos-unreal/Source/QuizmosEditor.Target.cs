using UnrealBuildTool;

public class QuizmosEditorTarget : TargetRules
{
	public QuizmosEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Quizmos");
	}
}
