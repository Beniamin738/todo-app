// Przeliczanie między rdzeniem (układ przepisu, 1 = 10 cm) a Unrealem (cm, z w górę). Jedyne miejsce, w którym to się dzieje.
// Włączaj ten plik ZAMIAST nagłówków rdzenia: Unreal ma makro PI, które psuje dz::PI, więc na czas włączania jest chowane.
// W warstwie Unreala pisz UE_DOUBLE_PI, nie dz::PI.
#pragma once
#include "CoreMinimal.h"
#pragma push_macro("PI")
#pragma push_macro("check")
#undef PI
#undef check
#include "DzMath.h"
#include "DzJson.h"
#include "DzData.h"
#include "DzBench.h"
#include "DzGame.h"
#pragma pop_macro("check")
#pragma pop_macro("PI")
#include <string>

constexpr double DZ_CM = 10.0; // jednostka przepisu w centymetrach

inline FVector DzToUE(const dz::Vec3 V) { return FVector(V.x, V.z, V.y) * DZ_CM; }
// Kierunek albo skala osi: bez mnożenia przez 10
inline FVector DzKierunek(const dz::Vec3 V) { return FVector(V.x, V.z, V.y); }
inline FQuat DzToUE(const dz::Quat Q) { return FQuat(-Q.x, -Q.z, -Q.y, Q.w); }
inline FTransform DzToUE(const dz::Xform& X) { return FTransform(DzToUE(X.rot), DzToUE(X.pos), DzKierunek(X.scale)); }
inline dz::Vec3 DzFromUE(const FVector& V) { return dz::Vec3{V.X / DZ_CM, V.Z / DZ_CM, V.Y / DZ_CM}; }
inline dz::Vec3 DzKierunekZUE(const FVector& V) { return dz::Vec3{V.X, V.Z, V.Y}; }
inline dz::Quat DzFromUE(const FQuat& Q) { return dz::Quat{-Q.X, -Q.Z, -Q.Y, Q.W}; }

inline FString DzS(const std::string& S) { return FString(UTF8_TO_TCHAR(S.c_str())); }
inline std::string DzS(const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); }

// Nazwa zasobu: bez polskich znaków, odstępów i kropek
inline FString DzAscii(const FString& S)
{
	static const TCHAR* const Z = TEXT("\u0105\u0107\u0119\u0142\u0144\u00F3\u015B\u017A\u017C\u0104\u0106\u0118\u0141\u0143\u00D3\u015A\u0179\u017B");
	static const TCHAR* const Na = TEXT("acelnoszzACELNOSZZ");
	FString W; W.Reserve(S.Len());
	for (int32 I = 0; I < S.Len(); ++I)
	{
		TCHAR C = S[I];
		for (int32 K = 0; Z[K]; ++K) if (Z[K] == C) { C = Na[K]; break; }
		const bool bDobry = (C >= TEXT('a') && C <= TEXT('z')) || (C >= TEXT('A') && C <= TEXT('Z')) || (C >= TEXT('0') && C <= TEXT('9')) || C == TEXT('_');
		W.AppendChar(bDobry ? C : TEXT('_'));
	}
	return W;
}

// Tablica [x, y, z] z JSON; przy braku wartość domyślna
inline dz::Vec3 DzVec(const dz::Json& J, const dz::Vec3 Brak = dz::Vec3())
{
	return J.isArray() && J.size() >= 3 ? dz::Vec3{J[0].num(), J[1].num(), J[2].num()} : Brak;
}
