"""Testy skryptów edytora bez Unreala: python3 testy/skrypty.py
HLSL z materialy_ue.py kompiluje się tu jako C++ (clang, wektory ext_vector_type) i liczy na próbkach."""
import os, re, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True

# ---------- HLSL jako C++ ----------
HLSL_H = r'''
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <type_traits>
#include <vector>
#include <thread>
#include <string>
typedef unsigned int uint;
typedef float float2 __attribute__((ext_vector_type(2))); typedef float float3 __attribute__((ext_vector_type(3))); typedef float float4 __attribute__((ext_vector_type(4)));
typedef int int2 __attribute__((ext_vector_type(2))); typedef int int3 __attribute__((ext_vector_type(3)));
static inline float2 mk2(float a, float b) { float2 r; r.x = a; r.y = b; return r; }
static inline float3 mk3(float a, float b, float c) { float3 r; r.x = a; r.y = b; r.z = c; return r; }
static inline float3 mk3(float2 a, float c) { return mk3(a.x, a.y, c); }
static inline float4 mk4(float a, float b, float c, float d) { float4 r; r.x = a; r.y = b; r.z = c; r.w = d; return r; }
static inline float4 mk4(float3 a, float d) { return mk4(a.x, a.y, a.z, d); }
static inline int3 mki(int a, int b, int c) { int3 r; r.x = a; r.y = b; r.z = c; return r; }
static inline int3 mki(float3 a) { return mki(int(a.x), int(a.y), int(a.z)); }
#define F1(N, E) static inline float N(float x) { return E; } static inline float2 N(float2 v) { return mk2(N(v.x), N(v.y)); } static inline float3 N(float3 v) { return mk3(N(v.x), N(v.y), N(v.z)); }
F1(hfloor, std::floor(x)) F1(hceil, std::ceil(x)) F1(saturate, x < 0.f ? 0.f : x > 1.f ? 1.f : x) F1(habs, std::fabs(x)) F1(hsqrt, std::sqrt(x))
#define F2(N, E) static inline float N(float a, float b) { return E; } static inline float2 N(float2 a, float2 b) { return mk2(N(a.x, b.x), N(a.y, b.y)); } static inline float3 N(float3 a, float3 b) { return mk3(N(a.x, b.x), N(a.y, b.y), N(a.z, b.z)); } static inline float3 N(float3 a, float b) { return N(a, mk3(b, b, b)); } static inline float3 N(float a, float3 b) { return N(mk3(a, a, a), b); }
F2(hmin, a < b ? a : b) F2(hmax, a > b ? a : b) F2(step, b >= a ? 1.f : 0.f)
static inline float clamp(float x, float a, float b) { return hmin(hmax(x, a), b); } static inline float2 clamp(float2 x, float2 a, float2 b) { return hmin(hmax(x, a), b); } static inline float3 clamp(float3 x, float a, float b) { return hmin(hmax(x, a), b); }
static inline float smoothstep(float a, float b, float x) { x = saturate((x - a) / (b - a)); return x * x * (3.f - 2.f * x); } static inline float3 smoothstep(float a, float b, float3 x) { return mk3(smoothstep(a, b, x.x), smoothstep(a, b, x.y), smoothstep(a, b, x.z)); }
template <class T> static inline T lerp(T a, T b, float t) { return a + (b - a) * t; }
static inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static inline float3 normalize(float3 a) { return a / std::sqrt(dot(a, a)); }
struct SamplerState {};
// Atlas próbny z filtrowaniem dwuliniowym i zawijaniem, jak sprzętowe
struct Texture2D
{
	int w = 1, h = 1; std::vector<float> d = std::vector<float>(4, 0.f);
	float4 px(int x, int y) const { x = ((x % w) + w) % w; y = ((y % h) + h) % h; const float* q = &d[size_t(y * w + x) * 4]; return mk4(q[0], q[1], q[2], q[3]); }
	float4 SampleLevel(SamplerState, float2 uv, float) const { float x = uv.x * w - .5f, y = uv.y * h - .5f; int i = int(std::floor(x)), j = int(std::floor(y)); return lerp(lerp(px(i, j), px(i + 1, j), x - i), lerp(px(i, j + 1), px(i + 1, j + 1), x - i), y - j); }
};
#define float2(...) mk2(__VA_ARGS__)
#define float3(...) mk3(__VA_ARGS__)
#define float4(...) mk4(__VA_ARGS__)
#define int3(...) mki(__VA_ARGS__)
#define floor hfloor
#define ceil hceil
#define abs habs
#define sqrt hsqrt
#define min hmin
#define max hmax
'''

HLSL_KONIEC = ''.join(f'#undef {n}\n' for n in 'float2 float3 float4 int3 floor ceil abs sqrt min max'.split())


def hlsl_na_cpp(nazwa, kod, wejscia, ile):
    """wejscia: {nazwa: typ}. Liczby dostają przyrostek f, reszta bez zmian"""
    kod = re.sub(r'(?<![\w.])(\d+\.\d*)(?![\df])', r'\1f', kod); a = []
    for n, t in wejscia.items(): a.append(f'{t} {n}'); a += [f'SamplerState {n}Sampler'] if t == 'const Texture2D&' else []
    kod = kod.replace('Texture2D T,', 'const Texture2D& T,')
    return f'static {"float" if ile == 1 else f"float{ile}"} {nazwa}({", ".join(a)})\n{{\n{kod}\n}}\n'


if __name__ == '__main__': print('szkic')
