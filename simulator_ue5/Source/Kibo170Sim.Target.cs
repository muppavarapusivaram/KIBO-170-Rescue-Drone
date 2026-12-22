using UnrealBuildTool;
using System.Collections.Generic;

public class Kibo170SimTarget : TargetRules
{
	public Kibo170SimTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Kibo170Sim");
	}
}
