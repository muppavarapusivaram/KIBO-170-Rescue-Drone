using UnrealBuildTool;
using System.Collections.Generic;

public class Kibo170SimEditorTarget : TargetRules
{
	public Kibo170SimEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Kibo170Sim");
	}
}
