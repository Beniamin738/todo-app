using System.IO;
using UnrealBuildTool;

// Rdzeń gry w czystym C++20. Moduł zewnętrzny: daje same nagłówki, a jego pliki .cpp kompiluje moduł DrugieZycie
// przez Rdzen_*.cpp. Dzięki temu nie trzeba eksportować symboli z DLL w edytorze ani powielać kodu, a w paczce
// (jeden plik wykonywalny) nic nie jest zdefiniowane dwa razy.
public class DzCore : ModuleRules
{
	public DzCore(ReadOnlyTargetRules Target) : base(Target)
	{
		Type = ModuleType.External;
		PublicIncludePaths.Add(Path.Combine(ModuleDirectory, "Public"));
	}
}
