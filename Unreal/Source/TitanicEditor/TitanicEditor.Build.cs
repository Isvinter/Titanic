using UnrealBuildTool;
public class TitanicEditor : ModuleRules
{
	public TitanicEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivateDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "UnrealEd", "MeshDescription", "StaticMeshDescription", "AssetRegistry", "PhysicsCore", "Titanic" });
	}
}
