using UnrealBuildTool;
public class ShahratEditorTarget : TargetRules
{
	public ShahratEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V5;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Shahrat");
	}
}
