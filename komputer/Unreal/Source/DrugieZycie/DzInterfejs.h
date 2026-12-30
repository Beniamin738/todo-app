// Cały interfejs gry w jednym widżecie. ADzGracz dodaje go do okna gry.
#pragma once
#include "CoreMinimal.h"
#include "Templates/SharedPointer.h"

class SWidget; class UDzGra;

TSharedRef<SWidget> DzUtworzInterfejs(UDzGra* Gra);
