#!/bin/sh
# Kompiluje rdzeń ekonomii z sanitizerami, odtwarza rozgrywki z js/state.js i sprawdza zgodność. DZ_TMP: katalog na pliki pośrednie
set -e
cd "$(dirname "$0")/.."; T="${DZ_TMP:-${TMPDIR:-/tmp}/dz-gra}"; mkdir -p "$T"; R=Unreal/Source/DzCore; SRC="$R/Private/DzData.cpp $R/Private/DzGame.cpp testy/gra.cpp"
W="-std=c++20 -Wall -Wextra -Wshadow -Werror -fno-exceptions -fno-rtti -I$R/Public"; S="-fsanitize=address,undefined,float-cast-overflow -fno-sanitize-recover=all"
# Nie każdy clang ma biblioteki sanitizerów: wtedy clang sprawdza ostrzeżenia, a program buduje g++
CXX=clang++; echo 'int main(){}' > "$T/proba.cpp"; if ! clang++ $S "$T/proba.cpp" -o "$T/proba" 2>/dev/null; then CXX=g++; clang++ $W -fsyntax-only $SRC & P="$!"; fi
for f in $SRC; do $CXX $W $S -O1 -g1 -c "$f" -o "$T/$(basename "$f" .cpp).o" & P="$P $!"; done
node testy/porownaj.mjs "$T/ruchy.jsonl"
for p in $P; do wait "$p"; done
$CXX $S "$T/DzData.o" "$T/DzGame.o" "$T/gra.o" -o "$T/gra"
"$T/gra" dane "$T/ruchy.jsonl"
