using UnrealBuildTool;

public class Quizmos : ModuleRules
{
	public Quizmos(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core", "CoreUObject", "Engine", "InputCore",
			"UMG", "Slate", "SlateCore",
			"Json", "JsonUtilities",
			"OnlineSubsystem", "OnlineSubsystemUtils", "NetCore", "AIModule", "Sockets"
		});

		DynamicallyLoadedModuleNames.Add("OnlineSubsystemNull");
	}
}
