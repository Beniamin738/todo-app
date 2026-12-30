#!/bin/bash
# Sprawdza budowanie wersji na Windows bez Windows i bez Unreala:
# pliki .bat/.ps1 (BOM, CRLF, składnia zgodna z PowerShell 5.1), ini, ikonę i suche przejście z atrapą silnika.
# PWSH=ścieżka wskazuje gotowy PowerShell, inaczej szuka w PATH albo pobiera do katalogu roboczego.
set -u
K=$(cd "$(dirname "$0")/.." && pwd); R=${DZ_ROBOCZY:-$(mktemp -d)}; mkdir -p "$R"
ZLE=0; ok(){ echo "  ok    $1"; }; zle(){ echo "  ŹLE   $1"; ZLE=$((ZLE+1)); }
spr(){ local o=$1; shift; if "$@" >/dev/null 2>&1; then ok "$o"; else zle "$o"; fi; }

echo "Pliki"
python3 -I - "$K" <<'P' || ZLE=$((ZLE+1))
import sys,os,re,struct
K=sys.argv[1];bl=0
def s(w,o):
    global bl
    print('  ok   ' if w else '  ŹLE  ',o);bl+=not w
def b(p):
    try:return open(os.path.join(K,p),'rb').read()
    except OSError:return b''
for p in ('ZBUDUJ.bat','URUCHOM_W_EDYTORZE.bat'):
    d=b(p);s(d and not re.search(rb'(?<!\r)\n|\r(?!\n)',d) and all(c<128 for c in d),p+': CRLF, samo ASCII')
    s(b'pause' in d and b'chcp 65001' in d and b'-ExecutionPolicy Bypass' in d and b'Set-ExecutionPolicy' not in d,p+': okno zostaje, zasady systemu nietknięte')
    e=set(re.findall(rb'^:(\w+)',d,re.M));s(set(re.findall(rb'goto (\w+)',d))<=e,p+': etykiety istnieją')
for p in ('narzedzia/zbuduj.ps1','narzedzia/skrot.ps1'):
    d=b(p);s(d.startswith(b'\xef\xbb\xbf') and d.count(b'\xef\xbb\xbf')==1 and not re.search(rb'(?<!\r)\n|\r(?!\n)',d),p+': UTF-8 z BOM, CRLF')
    t=d.decode('utf-8-sig');s(not re.search(r'Set-ExecutionPolicy|RunAs|Set-ItemProperty|New-ItemProperty|SetEnvironmentVariable',t),p+': nic nie zmienia w systemie')
d=b('Unreal/Build/Windows/Application.ico')
n=struct.unpack('<HHH',d[:6]) if len(d)>6 else (0,0,0);r=[]
for i in range(n[2]):
    w,h,_,_,_,bpp,l,o=struct.unpack('<BBBBHHII',d[6+16*i:22+16*i]);r.append(w or 256);bl+=o+l>len(d)
s(n[:2]==(0,1) and {16,32,48,256}<=set(r),f'ikona: {r}')
d=b('Unreal/Content/Splash/Splash.bmp');s(d[:2]==b'BM' and struct.unpack('<H',d[28:30])==(24,),'ekran startowy: BMP 24 bity')
I={}
for f in ('Engine','Game','Input','GameUserSettings'):
    p=f'Unreal/Config/Default{f}.ini';sek=None;zly=[];wid=set()
    for nr,l in enumerate(b(p).decode('utf-8').split('\n'),1):
        l=l.rstrip('\r')
        if not l or l[0]==';':continue
        m=re.fullmatch(r'\[([^\]]+)\]',l)
        if m:
            sek=m[1]
            if sek in I.setdefault(f,{}):zly.append((nr,'sekcja drugi raz'))
            I[f].setdefault(sek,{});continue
        m=re.fullmatch(r'([+\-.!]?)([A-Za-z][\w.]*)=(.*)',l)
        if not m or not sek or m[3]!=m[3].strip():zly.append((nr,l));continue
        if not m[1]:
            if (sek,m[2]) in wid:zly.append((nr,'klucz drugi raz'))
            wid.add((sek,m[2]))
        if m[3].count('(')!=m[3].count(')') or m[3].count('"')%2:zly.append((nr,'nawias albo cudzysłów'))
        I[f][sek].setdefault(m[2],[]).append(m[3])
    s(not zly and f in I,f'{p}: poprawny {zly or ""}')
g=I['Engine']['/Script/EngineSettings.GameMapsSettings'];pak=I['Game']['/Script/UnrealEd.ProjectPackagingSettings']
s(g['GameDefaultMap']==['/Game/Mapy/Lombard.Lombard'] and pak['MapsToCook']==['(FilePath="/Game/Mapy/Lombard")'],'mapa startowa trafia do paczki')
s(pak['DirectoriesToAlwaysStageAsUFS']==['(Path="Dane")','(Path="Slate")'],'Dane i Slate trafiają do paczki')
z=''.join(open(os.path.join(a,f),encoding='utf-8',errors='replace').read() for a,_,fs in os.walk(os.path.join(K,'Unreal/Source/DrugieZycie')) for f in fs if f.endswith(('.h','.cpp')))
# każdy folder /Game/... wymieniony w kodzie musi być gotowany
kod=set(re.findall(r'/Game/([A-Za-z]+)/',z));got={re.search(r'/Game/(\w+)',x)[1] for x in pak['DirectoriesToAlwaysCook']}|{'Mapy'}
s(kod<=got,f'foldery z kodu są gotowane {sorted(kod-got) or ""}')
s('ADzTryb' in z,'klasa DzTryb istnieje w kodzie') if z else print('  ---   nie ma jeszcze kodu DrugieZycie')
for p in ('Unreal/DrugieZycie.uproject','Unreal/Source/DrugieZycie.Target.cs','Unreal/Source/DrugieZycieEditor.Target.cs','Unreal/Skrypty/przygotuj.py','Unreal/Skrypty/materialy_ue.py','Unreal/Skrypty/importuj.py','Unreal/Skrypty/poziom.py','CZYTAJ.md','.gitattributes','Unreal/.gitignore'):s(os.path.exists(os.path.join(K,p)),'jest '+p)
naj=max((len(os.path.relpath(os.path.join(a,f),K+'/Unreal')) for q in ('Source','Import','Content','Skrypty') for a,_,fs in os.walk(K+'/Unreal/'+q) for f in fs),default=0)
s(naj<110,f'najdłuższa ścieżka w projekcie: {naj} znaków')
sys.exit(bl>0)
P

# ---------- PowerShell ----------
PWSH=${PWSH:-$(command -v pwsh || true)}
if [ -z "$PWSH" ]; then
  mkdir -p "$R/pwsh"
  curl -fsSL https://github.com/PowerShell/PowerShell/releases/download/v7.4.6/powershell-7.4.6-linux-x64.tar.gz | tar xz -C "$R/pwsh" 2>/dev/null && chmod +x "$R/pwsh/pwsh" && PWSH=$R/pwsh/pwsh
fi
[ -x "$PWSH" ] || { echo "PowerShell: nie ma i nie da się pobrać, pomijam suche przejście"; exit $((ZLE>0)); }

echo "Składnia"
cat > "$R/skladnia.ps1" <<'P'
$zle = 0
foreach ($f in $args) {
  $t = $null; $e = $null
  $a = [Management.Automation.Language.Parser]::ParseFile($f, [ref]$t, [ref]$e)
  foreach ($x in $e) { "$f $($x.Extent.StartLineNumber): $($x.Message)"; $zle++ }
  # czego nie zna PowerShell 5.1
  foreach ($x in $t) { if ("$($x.Kind)" -in 'QuestionMark', 'QuestionQuestion', 'QuestionQuestionEquals', 'QuestionDot', 'QuestionLBracket', 'AndAnd', 'OrOr') { "$f $($x.Extent.StartLineNumber): $($x.Text) działa dopiero w PowerShell 7"; $zle++ } }
  # polski cudzysłów w napisie z podwójnym cudzysłowem kończy napis
  foreach ($x in $a.FindAll({ $args[0] -is [Management.Automation.Language.ExpandableStringExpressionAst] -or $args[0] -is [Management.Automation.Language.StringConstantExpressionAst] }, $true)) { if ("$($x.StringConstantType)" -eq 'DoubleQuoted' -and $x.Extent.Text.Trim('"') -match "[\u201c\u201d\u201e]") { "$f $($x.Extent.StartLineNumber): polski cudzysłów"; $zle++ } }
}
exit $zle
P
spr "zbuduj.ps1 i skrot.ps1 (PowerShell 5.1)" "$PWSH" -NoProfile -File "$R/skladnia.ps1" "$K/narzedzia/zbuduj.ps1" "$K/narzedzia/skrot.ps1"

# ---------- suche przejście ----------
echo "Suche przejście"
S="$R/Łąka i gra"; rm -rf "$S"; mkdir -p "$S/komputer/narzedzia" "$S/dom/Desktop" "$S/tmp"
P="$S/komputer/Unreal"; mkdir -p "$P"/{Source,Import,Skrypty}
cp "$K"/narzedzia/{zbuduj,skrot}.ps1 "$S/komputer/narzedzia/"; cp -r "$K/Unreal/Config" "$P/"; mkdir -p "$P/Build/Windows" "$P/Content"; cp "$K/Unreal/Build/Windows/Application.ico" "$P/Build/Windows/"
echo '{ "FileVersion": 3, "EngineAssociation": "5.4", "Opis": "żółć" }' > "$P/DrugieZycie.uproject"
echo x > "$P/Source/a.cpp"; echo x > "$P/Import/a.glb"; mkdir -p "$S/komputer/dane"; echo '{}' > "$S/komputer/dane/gra.json"
for i in materialy_ue importuj poziom; do echo "# $i" > "$P/Skrypty/$i.py"; done
echo 'import os,shutil
p=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.makedirs(p+"/Content/Dane",exist_ok=True);shutil.copy(p+"/../dane/gra.json",p+"/Content/Dane/gra.json")' > "$P/Skrypty/przygotuj.py"
# atrapa Unreala: polecenia zapisują argumenty, plik $S/psuj mówi, co ma się nie udać
silnik(){ local E="$1/Engine"; mkdir -p "$E"/Build/BatchFiles "$E"/Binaries/Win64 "$E"/Binaries/ThirdParty/Python3/Win64 "$E"/Config/Windows
  echo "{\"MajorVersion\":5,\"MinorVersion\":$2,\"PatchVersion\":1}" > "$E/Build/Build.version"; : > "$E/Build/InstalledBuild.txt"
  echo '{ // uwaga
 "MainVersion": "10.0.22621.0", "MinimumVisualCppVersion": "14.38.33130", "PreferredVisualCppVersions": [ "14.38.33130-14.38.99999", "14.44.35207-14.44.99999" ] }' > "$E/Config/Windows/Windows_SDK.json"
  printf '#!/bin/bash\necho "python $*" >> "$DZ/slad"\nexec python3 "$@"\n' > "$E/Binaries/ThirdParty/Python3/Win64/python.exe"
  cat > "$E/Build/BatchFiles/Build.bat" <<'X'
#!/bin/bash
echo "build $*" >> "$DZ/slad"; echo "[1/2] Compile a.cpp"
if grep -qs kod "$DZ/psuj"; then echo 'C:\gra\a.cpp(12): error C2039: "x": is not a member'; exit 6; fi
mkdir -p "$DZ/komputer/Unreal/Binaries/Win64"; echo dll > "$DZ/komputer/Unreal/Binaries/Win64/UnrealEditor-DrugieZycie.dll"
X
  cat > "$E/Binaries/Win64/UnrealEditor-Cmd.exe" <<'X'
#!/bin/bash
echo "edytor $*" >> "$DZ/slad"; C="$DZ/komputer/Unreal/Content"; echo "LogPython: Using Python 3.11"
case "$*" in *importuj*) n=importuj;; *poziom*) n=poziom;; *) n=materialy_ue;; esac
if [ $n = importuj ]; then
  if grep -qs import "$DZ/psuj"; then echo "LogPython: Error: Traceback (most recent call last):"; echo "LogPython: Error: ValueError: zepsute"; exit 1; fi
  mkdir -p "$C/Przedmioty"; i=$(ls "$C/Przedmioty" | wc -l); echo "$i" > "$C/Przedmioty/SM_$i.uasset"
  [ $i -lt 2 ] && { echo "Unhandled Exception: EXCEPTION_ACCESS_VIOLATION"; exit 3; }
fi
[ $n = poziom ] && { mkdir -p "$C/Mapy"; echo m > "$C/Mapy/Lombard.umap"; }
echo "LogPython: DZ_GOTOWE $n"; echo "Warning/Error Summary"; exit 1
X
  cat > "$E/Build/BatchFiles/RunUAT.bat" <<'X'
#!/bin/bash
echo "uat $*" >> "$DZ/slad"
grep -qs paczka "$DZ/psuj" && { echo "ERROR: Cook failed."; echo "LogInit: error: There is not enough space on the disk" >&2; exit 25; }
for a in "$@"; do case "$a" in -archivedirectory=*) d=${a#*=};; esac; done
mkdir -p "$d/Windows"; echo gra > "$d/Windows/DrugieZycie.exe"; echo "BUILD SUCCESSFUL"
X
  printf '#!/bin/bash\necho "okno $*" >> "$DZ/slad"\n' > "$E/Binaries/Win64/UnrealEditor.exe"
  chmod +x "$E"/Build/BatchFiles/*.bat "$E"/Binaries/Win64/*.exe "$E"/Binaries/ThirdParty/Python3/Win64/python.exe; }
silnik "$S/Epic Games/UE_5.3" 3; silnik "$S/Epic Games/UE_5.4" 4; silnik "$S/Epic Games/UE_5.6" 6
mkdir -p "$S/pd/Epic/UnrealEngineLauncher" "$S/pf/Microsoft Visual Studio/Installer" "$S/vs/VC/Tools/MSVC/14.44.35207"
python3 -I - "$S" <<'X'
import json,sys
S=sys.argv[1];json.dump({"InstallationList":[{"InstallLocation":f"{S}/Epic Games/UE_{v}","AppName":f"UE_{v}"} for v in ("5.3","5.6","5.4")]+[{"InstallLocation":"/nic","AppName":"Gra"}]},open(S+"/pd/Epic/UnrealEngineLauncher/LauncherInstalled.dat","w"))
X
printf '#!/bin/bash\necho "%s"\n' "$S/vs" > "$S/pf/Microsoft Visual Studio/Installer/vswhere.exe"; chmod +x "$S/pf/Microsoft Visual Studio/Installer/vswhere.exe"
# WScript.Shell udaje obiekt, który zapisuje pola do pliku; DZ_ANSI=1 gubi polskie litery jak angielski Windows
cat > "$R/udawany.ps1" <<'P'
param([string]$Skrypt)
function global:New-Object { param([string]$TypeName, [object[]]$ArgumentList, [string]$ComObject, [hashtable]$Property)
  if (-not $ComObject) { $h = @{ TypeName = $TypeName }; if ($ArgumentList) { $h.ArgumentList = $ArgumentList }; if ($Property) { $h.Property = $Property }; return Microsoft.PowerShell.Utility\New-Object @h }
  $o = [pscustomobject]@{}
  $o | Add-Member ScriptMethod CreateShortcut { param($p) $s = [pscustomobject]@{ Plik = $p; TargetPath = ''; WorkingDirectory = ''; IconLocation = ''; Description = '' }
    if (Test-Path -LiteralPath $p) { $j = Get-Content -LiteralPath $p -Raw | ConvertFrom-Json; foreach ($n in 'TargetPath', 'WorkingDirectory', 'IconLocation') { $s.$n = $j.$n } }
    $s | Add-Member ScriptMethod Save { $t = $this | Select-Object TargetPath, WorkingDirectory, IconLocation, Description | ConvertTo-Json; if ($env:DZ_ANSI) { $t = $t -replace '[^\x00-\x7f]', '?' }; [IO.File]::WriteAllText($this.Plik, $t) }
    return $s }
  return $o }
& $Skrypt @args
exit $LASTEXITCODE
P
bud(){ : > "$S/slad"; env DZ="$S" HOME="$S/dom" ProgramData="$S/pd" LOCALAPPDATA="$S/tmp" "ProgramFiles(x86)=$S/pf" DZ_ANSI="${ANSI:-}" "$PWSH" -NoProfile -File "$R/udawany.ps1" "$S/komputer/narzedzia/zbuduj.ps1" "$@" > "$S/wyjscie" 2>&1; }
ma(){ grep -qF -- "$2" "$S/$1"; }; nie(){ ! ma "$@"; }; ile(){ [ "$(grep -c "^$1" "$S/slad")" = "$2" ]; }

bud -TylkoSprawdz; spr "-TylkoSprawdz: wszystko jest, kod 0" [ $? = 0 ]; spr "-TylkoSprawdz niczego nie zapisuje" [ ! -e "$P/Saved" ]
spr "wybiera najnowszy silnik" ma wyjscie "UE_5.6"
mv "$S/pf" "$S/pf0"; bud; spr "bez Visual Studio: kod 2" [ $? = 2 ]; spr "  mówi, co zainstalować" ma wyjscie "Desktop development with C++"; spr "  bez śladów" [ ! -e "$P/Saved" ]; mv "$S/pf0" "$S/pf"
mv "$S/pd" "$S/pd0"; bud; spr "bez Unreala: kod 2" [ $? = 2 ]; spr "  mówi, skąd go wziąć" ma wyjscie "Epic Games Launcher"
bud -Unreal "$S/Epic Games/UE_5.3"; spr "za stary Unreal: kod 2" [ $? = 2 ]
bud -TylkoSprawdz -Unreal "$S/Epic Games/UE_5.4/Engine"; spr "silnik podany parametrem" ma wyjscie "UE_5.4"; mv "$S/pd0" "$S/pd"
mv "$S/vs/VC/Tools/MSVC/14.44.35207" "$S/vs/VC/Tools/MSVC/14.30.1"; bud -TylkoSprawdz; spr "za stary kompilator: kod 2" [ $? = 2 ]
mv "$S/vs/VC/Tools/MSVC/14.30.1" "$S/vs/VC/Tools/MSVC/14.51.1"; bud -TylkoSprawdz; spr "nietypowy kompilator: tylko uwaga" ma wyjscie "najlepiej lubi kompilator 14.38 albo 14.44"; mv "$S/vs/VC/Tools/MSVC/14.51.1" "$S/vs/VC/Tools/MSVC/14.44.35207"

echo kod > "$S/psuj"; bud; spr "błąd kompilacji: kod 1" [ $? = 1 ]; spr "  pokazuje wiersz i radę" ma wyjscie "error C2039"; spr "  dalej nie idzie" ile edytor 0
echo import > "$S/psuj"; bud; spr "błąd importu: kod 1" [ $? = 1 ]; spr "  wznawia, nie powtarza danych" ile python 0; spr "  materiały raz, import dwie próby" ile edytor 3; spr "  pokazuje błąd Pythona" ma wyjscie "ValueError: zepsute"
echo paczka > "$S/psuj"; bud; spr "błąd paczki: kod 1" [ $? = 1 ]; spr "  nie kompiluje drugi raz" ile build 0; spr "  import ponawiany, dopóki rośnie" ile edytor 5; spr "  rada o miejscu na dysku" ma wyjscie "Skończyło się miejsce"
rm "$S/psuj"; bud; spr "koniec: kod 0" [ $? = 0 ]; spr "  tylko paczka" [ "$(cut -d' ' -f1 "$S/slad" | sort -u)" = uat ]
L="$S/dom/Desktop/Drugie Życie.lnk"; spr "  skrót na pulpicie wskazuje grę" grep -qF "Gotowe/Windows/DrugieZycie.exe" "$L"; spr "  skrót ma ikonę" grep -qF "DrugieZycie.ico,0" "$L"; spr "  bez pliku tymczasowego" [ ! -e "$S/dom/Desktop/DrugieZycie-tymczasowy.lnk" ]
spr "  ścieżka ze spacją i polskimi literami dociera w całości" ma slad "-project=$P/DrugieZycie.uproject"
spr "  wersja silnika w .uproject, reszta bez zmian" [ "$(cat "$P/DrugieZycie.uproject")" = '{ "FileVersion": 3, "EngineAssociation": "5.6", "Opis": "żółć" }' ]
bud; spr "drugi raz: nic do roboty" [ $? = 0 -a ! -s "$S/slad" ]
echo y > "$P/Source/b.cpp"; bud; spr "zmiana kodu: kompilacja i dalej, bez danych" [ "$(cut -d' ' -f1 "$S/slad" | uniq | tr '\n' ' ')" = "build edytor uat " ]
echo y >> "$P/Config/DefaultGame.ini"; bud; spr "zmiana ustawień: sama paczka" [ "$(cut -d' ' -f1 "$S/slad" | uniq | tr '\n' ' ')" = "uat " ]
bud -OdNowa; spr "-OdNowa robi wszystko" [ "$(cut -d' ' -f1 "$S/slad" | uniq | tr '\n' ' ')" = "python build edytor uat " ]
bud -Edytor; sleep 1; spr "-Edytor: bez paczki, otwiera projekt" [ "$(cat "$S/slad")" = "okno $P/DrugieZycie.uproject" ]
rm "$L"; ANSI=1 bud; spr "obcięte litery w skrócie wykryte" ma wyjscie "skrót się nie utworzył"
env HOME="$S/dom" "$PWSH" -NoProfile -File "$R/udawany.ps1" "$S/komputer/narzedzia/skrot.ps1" -Usun >/dev/null 2>&1; spr "skrot.ps1 -Usun bez skrótu nie zgłasza błędu" [ $? = 0 ]
[ $ZLE = 0 ] && echo "Wszystko dobrze." || echo "Błędy: $ZLE (katalog roboczy: $R)"
exit $((ZLE>0))
