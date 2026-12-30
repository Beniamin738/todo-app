using UnrealBuildTool;

public class DrugieZycieTarget : TargetRules
{
	public DrugieZycieTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		// Latest: te same ustawienia, z którymi zbudowano zainstalowany silnik, bez zależności od jego wersji
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("DrugieZycie");
	}
}
