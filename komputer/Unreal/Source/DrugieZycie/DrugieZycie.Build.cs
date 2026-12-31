using System.IO;
using UnrealBuildTool;

public class DrugieZycie : ModuleRules
{
	public DrugieZycie(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivatePCHHeaderFile = "DrugieZycie.h";
		CppStandard = CppStandardVersion.Cpp20;
		bUseUnity = false; // pliki rdzenia mają własne nazwy lokalne, nie wolno ich sklejać

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "DzCore" });
		PrivateDependencyModuleNames.AddRange(new string[] { "ApplicationCore", "Slate", "SlateCore", "RHI", "RenderCore", "PhysicsCore", "ImageWrapper" });

		// Każdy plik rdzenia potrzebuje małego pliku Rdzen_<nazwa>.cpp w tym katalogu. Gdy rdzeń urośnie, brakujący powstanie tutaj.
		string Rdzen = Path.Combine(ModuleDirectory, "..", "DzCore", "Private");
		if (Directory.Exists(Rdzen))
		{
			foreach (string Plik in Directory.GetFiles(Rdzen, "*.cpp"))
			{
				string Nazwa = Path.GetFileName(Plik);
				string Most = Path.Combine(ModuleDirectory, "Rdzen_" + Nazwa);
				if (!File.Exists(Most))
				{
					File.WriteAllText(Most, "#include \"DzRdzenWstep.h\"\n#include \"../DzCore/Private/" + Nazwa + "\"\n");
				}
			}
		}
	}
}
