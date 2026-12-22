using UnrealBuildTool;

public class Kibo170Sim : ModuleRules
{
	public Kibo170Sim(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"Sockets",
			"Networking",
			"RenderCore",
			"RHI",
			"ImageWrapper",
			"Niagara",
			"ProceduralMeshComponent",
			"UMG",
			"Slate",
			"SlateCore",
			"Json",
			"JsonUtilities"
		});
	}
}
