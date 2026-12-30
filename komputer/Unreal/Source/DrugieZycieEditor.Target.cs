using UnrealBuildTool;

public class DrugieZycieEditorTarget : TargetRules
{
	public DrugieZycieEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("DrugieZycie");
	}
}
