using UnrealBuildTool;

public class AccraStreetsTarget : TargetRules
{
    public AccraStreetsTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("AccraStreets");
    }
}
