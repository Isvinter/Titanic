using System.IO;
using UnrealBuildTool;
public class Titanic : ModuleRules
{
	public Titanic(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		OptimizeCode = CodeOptimization.Always;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "PhysicsCore", "Chaos", "Json", "ProceduralMeshComponent", "Slate", "SlateCore", "UMG", "RenderCore", "RHI" });
		PublicIncludePaths.Add(Path.GetFullPath(Path.Combine(ModuleDirectory, "../../../SimCore/include")));
		string Data = Path.GetFullPath(Path.Combine(ModuleDirectory, "../../../Data"));
		foreach (string F in new string[] { "hull.txt", "ship.txt", "rooms.json" })
			RuntimeDependencies.Add("$(ProjectDir)/Content/Data/" + F, Path.Combine(Data, F), StagedFileType.NonUFS);
	}
}
