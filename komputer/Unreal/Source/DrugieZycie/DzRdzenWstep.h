// Tylko dla plików Rdzen_*.cpp: rdzeń jest czystym C++, więc zdejmujemy z drogi makra Unreala i ostrzeżenia, które Unreal zamienia w błędy.
#include "DzPrzelicz.h"
#undef PI
#undef check
#undef verify
#undef ensure
#undef TEXT
#if defined(__clang__)
	#pragma clang diagnostic ignored "-Wshadow"
	#pragma clang diagnostic ignored "-Wunused-variable"
	#pragma clang diagnostic ignored "-Wunused-function"
	#pragma clang diagnostic ignored "-Wfloat-conversion"
#elif defined(_MSC_VER)
	#pragma execution_character_set("utf-8") // polskie napisy rdzenia zostają w UTF-8
	#pragma warning(disable : 4100 4189 4244 4245 4267 4305 4309 4456 4457 4458 4459 4505 4701 4702 4703 4800 4996)
#endif
