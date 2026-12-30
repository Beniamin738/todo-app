// Matematyka rdzenia. Układ jak w przepisach: x w prawo, y w górę, z do patrzącego, prawoskrętny; 1 jednostka przepisu = 10 cm w Unrealu.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace dz {
// Unreal ma makro PI; poza tym plikiem jego wartość wraca
#pragma push_macro("PI")
#undef PI
constexpr double PI = 3.14159265358979323846;
#pragma pop_macro("PI")
inline double clamp(double x, double a, double b) { return std::max(a, std::min(b, x)); }
struct Vec2 { double x = 0, y = 0; };
inline Vec2 operator-(Vec2 a, Vec2 b) { return {a.x - b.x, a.y - b.y}; }
inline Vec2 operator+(Vec2 a, Vec2 b) { return {a.x + b.x, a.y + b.y}; }
inline double length(Vec2 a) { return std::hypot(a.x, a.y); }
struct Vec3 { double x = 0, y = 0, z = 0; };
inline Vec3 operator+(Vec3 a, Vec3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline Vec3 operator-(Vec3 a, Vec3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline Vec3 operator*(Vec3 a, double k) { return {a.x * k, a.y * k, a.z * k}; }
inline double dot(Vec3 a, Vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline Vec3 cross(Vec3 a, Vec3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline double length(Vec3 a) { return std::sqrt(dot(a, a)); }
inline Vec3 normalize(Vec3 a) { const double l = length(a); return l > 1e-12 ? a * (1 / l) : Vec3{0, 0, 1}; }
struct Quat {
	double x = 0, y = 0, z = 0, w = 1;
	static Quat axisAngle(Vec3 a, double t) { a = normalize(a); const double s = std::sin(t / 2); return {a.x * s, a.y * s, a.z * s, std::cos(t / 2)}; }
};
inline Quat operator*(Quat a, Quat b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
inline Quat conj(Quat q) { return {-q.x, -q.y, -q.z, q.w}; }
inline Vec3 rotate(Quat q, Vec3 v) { const Vec3 u{q.x, q.y, q.z}, t = cross(u, v) * 2.0; return v + t * q.w + cross(u, t); }
struct Xform { Vec3 pos; Quat rot; Vec3 scale{1, 1, 1}; };
// Powtarzalny los (xorshift), z możliwością podania ziarna w testach
struct Rng {
	uint64_t s = 0x9E3779B97F4A7C15ull;
	explicit Rng(uint64_t seed = 1) { s ^= seed * 0xBF58476D1CE4E5B9ull; if (!s) s = 1; for (int i = 0; i < 4; ++i) next(); }
	uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
	double operator()() { return static_cast<double>(next() >> 11) * (1.0 / 9007199254740992.0); }
	int below(int n) { return n > 0 ? static_cast<int>((*this)() * n) % n : 0; }
};
} // namespace dz
