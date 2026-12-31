// Szum i plamy na częściach: wspólne dla masek i stanowisk. Prywatne dla rdzenia.
#pragma once
#include "DzBench.h"

namespace dz {
double vnoise(double x, double y, double z);                 // jak w js/kit.js
bool rusts(const std::string& mat);                          // czy materiał rdzewieje
enum : uint8_t { VOX_METAL = 1, VOX_PAINT = 2 };
// Klasy wokseli według najbliższego punktu próbnego: rdza tylko na metalu, farba tylko na lakierowanym
void classify(const Mask&, const std::vector<SurfPoint>&, const std::vector<std::string>& mats, std::vector<uint8_t>& out);
// Plamy rdzy (thr: próg jak w js) na metalu; at i sd przesuwają wzór, żeby każda część i każdy egzemplarz miały własny
void rustPattern(Mask&, const std::vector<uint8_t>& cls, Vec3 at, double sd, double thr);
void fillClass(Mask&, const std::vector<uint8_t>& cls, int ch, uint8_t bit, uint8_t v);
} // namespace dz
