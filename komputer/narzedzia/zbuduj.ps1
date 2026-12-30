<#
  Buduje „Drugie Życie” i robi skrót na pulpicie. Zwykle uruchamia to ZBUDUJ.bat.
    -Unreal "D:\Epic\UE_5.6"  użyj tej wersji silnika zamiast najnowszej
    -TylkoSprawdz             wypisz podzespoły, sprawdź programy i nic nie rób
    -Edytor                   przygotuj projekt i otwórz go w edytorze zamiast robić paczkę
    -OdNowa                   zapomnij, co było już zrobione
    -Sprzatnij                po udanym budowaniu usuń pliki robocze bez pytania
#>
param([string]$Unreal = '', [switch]$TylkoSprawdz, [switch]$Edytor, [switch]$OdNowa, [switch]$Sprzatnij)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Utf8 = New-Object System.Text.UTF8Encoding $false
try { [Console]::OutputEncoding = $Utf8 } catch { }

. ([IO.Path]::Combine($PSScriptRoot, 'komputer.ps1'))      # Sciezka, Find-Silniki, Get-Podzespoly, Get-Ocena
$Gra = Sciezka $PSScriptRoot '..'
$Projekt = Sciezka $Gra 'Unreal'
$Plik = Sciezka $Projekt 'DrugieZycie.uproject'
$Dziennik = Sciezka $Projekt 'Saved/Budowanie'
$PlikStanu = Sciezka $Dziennik 'stan.json'
$Gotowe = Sciezka $Projekt 'Gotowe'
$Paczka = Sciezka $Gotowe 'Drugie Życie'      # ten folder można przenieść na inny komputer
$Zmiana = [Environment]::NewLine
$MiejsceRady = @('Najszybciej: Ustawienia Windows, System, Pamięć, Pliki tymczasowe. Opróżnij też Kosz i Pobrane.',
    'W Epic Games Launcher: Library, strzałka przy wersji silnika, Options, odznacz to, czego gra nie potrzebuje (lista w CZYTAJ.md).')
$Teraz = $null            # działający program podrzędny
$script:Numer = 0
$script:Ile = 5
$script:Niepelny = $false   # krok przeszedł z brakami: idziemy dalej, ale go nie odhaczamy

# ---------- pisanie na ekran i do dziennika ----------
function Zapisz([string]$t) { if (Test-Path -LiteralPath $Dziennik) { [IO.File]::AppendAllText((Sciezka $Dziennik 'budowanie.log'), ('{0:yyyy-MM-dd HH:mm:ss}  {1}{2}' -f (Get-Date), $t, $Zmiana), $Utf8) } }
function Pisz([string]$t, [string]$kolor = 'Gray') { Write-Host $t -ForegroundColor $kolor; Zapisz $t }
function Czas([TimeSpan]$c) { if ($c.TotalHours -ge 1) { return ('{0} godz. {1} min' -f [int][Math]::Floor($c.TotalHours), $c.Minutes) } elseif ($c.TotalMinutes -ge 1) { return ('{0} min {1} s' -f $c.Minutes, $c.Seconds) } else { return ('{0} s' -f [int]$c.TotalSeconds) } }

# Błąd z wyjaśnieniem dla gracza: pierwszy wiersz mówi co, następne co zrobić
function Stop-Budowe([string]$co, [string[]]$rady = @(), [string]$log = '') {
    $w = New-Object System.Exception $co
    $w.Data['rady'] = $rady; $w.Data['log'] = $log; $w.Data['nasz'] = $true
    throw $w
}

# ---------- sprawdzenie komputera (niczego nie zapisuje) ----------
function Test-Komputer {
    $braki = New-Object System.Collections.ArrayList
    $uwagi = New-Object System.Collections.ArrayList

    # 0. podzespoły
    foreach ($x in (Get-OpisKomputera $Komputer)) { Write-Host "  $x" }
    $script:Ocena = Get-Ocena $Komputer
    foreach ($x in $script:Ocena) {
        if ($x[1] -like 'Dysk: *') { continue }      # miejsce liczy dokładniej punkt 1
        if ($x[0] -eq 2) { [void]$braki.Add(@($x[1])) } elseif ($x[0] -eq 1) { [void]$uwagi.Add($x[1]) }
    }

    # 1. miejsce i ścieżka
    if ($Projekt.StartsWith('\\')) { [void]$braki.Add(@('Gra leży na dysku sieciowym.', 'Przenieś cały folder na zwykły dysk, na przykład do C:\Gry\DrugieZycie.')) }
    if ($Projekt.IndexOfAny('%&^!;[]`$'.ToCharArray()) -ge 0) { [void]$braki.Add(@("W ścieżce do gry jest znak, na którym wykładają się narzędzia Unreala (% & ^ ! ; [ ] `` $): $Projekt", 'Zmień nazwę folderu albo przenieś grę do C:\Gry\DrugieZycie.')) }
    if ($Projekt.Length -gt 100) { [void]$braki.Add(@("Ścieżka do gry jest za długa ($($Projekt.Length) znaków, może mieć 100): $Projekt", 'Przenieś folder bliżej początku dysku, na przykład do C:\Gry\DrugieZycie.')) }
    elseif ($Projekt -match '[^\x20-\x7e]') { [void]$uwagi.Add('W ścieżce do gry są polskie znaki. Zwykle to działa, ale gdyby budowanie się wykładało, przenieś folder do C:\Gry\DrugieZycie.') }
    if ($Projekt -match 'OneDrive') { [void]$uwagi.Add('Gra leży w OneDrive, który będzie wysyłał gigabajty plików roboczych. Lepiej przenieść ją do C:\Gry\DrugieZycie.') }
    foreach ($p in 'DrugieZycie.uproject', 'Source', 'Config', 'Import', 'Skrypty/przygotuj.py', 'Skrypty/materialy_ue.py', 'Skrypty/importuj.py', 'Skrypty/poziom.py') {
        if (-not (Test-Path -LiteralPath (Sciezka $Projekt $p))) { [void]$braki.Add(@("Brakuje pliku gry: Unreal\$p", 'Pobierz grę jeszcze raz i wypakuj całe archiwum, nie pojedyncze pliki.')) }
    }
    # Pierwsze budowanie potrzebuje najwięcej, następne korzystają z tego, co już leży na dysku
    $wolne = Get-WolneGB $Projekt
    $min = if (Test-Path -LiteralPath (Sciezka $Projekt 'Content/Mapy/Lombard.umap')) { 6 } else { 15 }
    if ($wolne -lt 0) { [void]$uwagi.Add("Nie udało się sprawdzić wolnego miejsca. Potrzeba co najmniej $min GB.") }
    elseif ($wolne -lt $min) { [void]$braki.Add(@("Na dysku z grą zostało $wolne GB, a budowanie potrzebuje co najmniej $min GB.") + $MiejsceRady) }
    elseif ($wolne -lt $min + 8) { [void]$uwagi.Add("Na dysku z grą zostało $wolne GB. Powinno wystarczyć, ale na styk. W trakcie niczego nie pobieraj.") }
    $w2 = if ($env:LOCALAPPDATA) { Get-WolneGB $env:LOCALAPPDATA } else { -1 }
    if ($w2 -ge 0 -and $w2 -lt 4) { [void]$braki.Add(@("Na dysku systemowym zostało $w2 GB, a kompilator i Windows potrzebują tam co najmniej 4 GB.") + $MiejsceRady) }

    # 2. Unreal
    $silnik = $null
    if ($Unreal) {
        $silnik = Get-Silnik $Unreal
        if (-not $silnik) { [void]$braki.Add(@("W podanym folderze nie ma kompletnego Unreal Engine: $Unreal", 'Podaj folder, w którym leży podfolder Engine, na przykład "C:\Program Files\Epic Games\UE_5.6".')) }
        elseif ($silnik.Wersja -lt [Version]'5.4') { [void]$braki.Add(@("Podany Unreal to wersja $($silnik.Krotko), a gra potrzebuje 5.4 lub nowszej.", 'Zainstaluj nowszą w Epic Games Launcher: Unreal Engine, Library, plus obok „Engine Versions”.')) }
    } else {
        $sa = @(Find-Silniki)
        $dobre = @($sa | Where-Object { $_.Wersja -ge [Version]'5.4' } | Sort-Object Wersja -Descending)
        if ($dobre.Count) { $silnik = $dobre[0] }
        elseif ($sa.Count) { [void]$braki.Add(@("Jest tylko Unreal $(($sa | ForEach-Object { $_.Krotko }) -join ', '), a gra potrzebuje 5.4 lub nowszego.", 'Epic Games Launcher: Unreal Engine, Library, plus obok „Engine Versions”, wybierz 5.6, Install.')) }
        else { [void]$braki.Add(@('Nie widzę Unreal Engine.', 'Zainstaluj Epic Games Launcher (epicgames.com), zaloguj się, potem: Unreal Engine, Library, plus obok „Engine Versions”, wybierz 5.6, Install.', 'Masz go w nietypowym miejscu? W wierszu poleceń: ZBUDUJ.bat -Unreal "D:\folder\UE_5.6"')) }
    }
    if ($silnik) {
        if ($silnik.Wersja -ge [Version]'5.8') { [void]$uwagi.Add("Unreal $($silnik.Krotko) jest nowszy niż wersje, pod które pisano grę (5.4 do 5.7). Gdyby kompilacja się nie udała, doinstaluj 5.6 i użyj: ZBUDUJ.bat -Unreal ""folder z UE_5.6""") }
        foreach ($p in 'Engine/Build/BatchFiles/Build.bat', 'Engine/Build/BatchFiles/RunUAT.bat', 'Engine/Binaries/ThirdParty/Python3/Win64/python.exe') {
            if (-not (Test-Path -LiteralPath (Sciezka $silnik.Folder $p))) { [void]$braki.Add(@("Unreal w $($silnik.Folder) jest niekompletny, brakuje: $p", 'Epic Games Launcher: Library, strzałka przy wersji silnika, Verify.')) }
        }
    }

    # 3. Visual Studio
    $vs = ''; $narz = @()
    $jak = @('Zainstaluj Visual Studio 2022 Community (visualstudio.microsoft.com, darmowe) albo otwórz Visual Studio Installer i kliknij Modyfikuj.',
        'Zaznacz dwa zestawy: programowanie aplikacji klasycznych w C++ (Desktop development with C++) i tworzenie gier w C++ (Game development with C++).')
    $jest = Get-VisualStudio
    $vs = @($jest | Where-Object { $_ })
    if (-not $vs.Count) { [void]$braki.Add(@($(if ($null -eq $jest) { 'Nie ma Visual Studio 2022 z C++. Unreal używa go do kompilacji gry.' } else { 'Visual Studio jest, ale bez kompilatora C++ (albo starsze niż 2022).' })) + $jak) }
    if ($vs.Count) {
        foreach ($p in $vs) { $m = Sciezka $p 'VC/Tools/MSVC'; if (Test-Path -LiteralPath $m) { $narz += @(Get-ChildItem -LiteralPath $m -Directory | ForEach-Object { $_.Name }) } }
        if ($silnik -and $narz.Count) {
            # Unreal sam mówi, których kompilatorów chce
            $sdk = Sciezka $silnik.Folder 'Engine/Config/Windows/Windows_SDK.json'
            if (Test-Path -LiteralPath $sdk) {
                $t = [IO.File]::ReadAllText($sdk)
                $min = if ($t -match '"MinimumVisualCppVersion"\s*:\s*"(\d+\.\d+)') { [Version]$Matches[1] } else { $null }
                $chce = @()
                if ($t -match '(?s)"PreferredVisualCppVersions"\s*:\s*\[(.*?)\]') { $chce = @([regex]::Matches($Matches[1], '"(\d+\.\d+)') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique) }
                $mam = @($narz | ForEach-Object { if ($_ -match '^\d+\.\d+') { $Matches[0] } } | Select-Object -Unique)
                $naj = @($mam | Sort-Object { [Version]$_ } -Descending)[0]
                if ($min -and $naj -and [Version]$naj -lt $min) { [void]$braki.Add(@("Kompilator C++ jest za stary: $naj, Unreal $($silnik.Krotko) chce co najmniej $min.", 'Otwórz Visual Studio Installer i kliknij Aktualizuj.')) }
                elseif ($chce.Count -and -not @($chce | Where-Object { $mam -contains $_ }).Count) { [void]$uwagi.Add("Unreal $($silnik.Krotko) najlepiej lubi kompilator $($chce -join ' albo '), a masz $($mam -join ', '). Gdyby kompilacja się nie udała: Visual Studio Installer, Modyfikuj, Poszczególne składniki, MSVC v143 w wersji $($chce[0]).") }
            }
        }
        if ($Windows) {
            $kity = @()
            foreach ($k in 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows Kits\Installed Roots', 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots') {
                try { $kr = (Get-ItemProperty -Path $k -ErrorAction Stop).KitsRoot10; if ($kr) { $kity += @(Get-ChildItem -LiteralPath (Sciezka $kr 'Include') -Directory -Filter '10.*' -ErrorAction Stop) } } catch { }
            }
            if (-not $kity.Count) { [void]$braki.Add(@('Brakuje Windows SDK.', 'Visual Studio Installer, Modyfikuj, Poszczególne składniki, zaznacz „Windows 11 SDK (10.0.22621)”.')) }
            if (-not (Test-Path 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Microsoft SDKs\NETFXSDK')) { [void]$uwagi.Add('Nie widzę .NET Framework SDK. Gdyby kompilacja o niego poprosiła: Visual Studio Installer, Modyfikuj, Poszczególne składniki, „.NET Framework 4.8 SDK”.') }
        }
    }

    # 4. otwarte programy blokują pliki
    foreach ($p in @(Get-Process -Name 'UnrealEditor', 'UnrealEditor-Cmd', 'DrugieZycie', 'DrugieZycie-Win64-Shipping' -ErrorAction SilentlyContinue)) {
        if ($p.ProcessName -like 'UnrealEditor*') { [void]$braki.Add(@('Edytor Unreala jest otwarty i blokuje pliki.', 'Zapisz, co masz, i zamknij go.')) } else { [void]$braki.Add(@('Gra jest właśnie uruchomiona.', 'Wyjdź z niej i spróbuj jeszcze raz.')) }
        break
    }

    if ($silnik) {
        Write-Host "  Unreal       $($silnik.Wersja)   $($silnik.Folder)"
        # obca zmienna w DefaultScalability.ini wywraca pakowanie dopiero na końcu, więc sprawdzamy od razu
        try {
            $baza = [IO.File]::ReadAllText((Sciezka $silnik.Folder 'Engine/Config/BaseScalability.ini'))
            $obce = @([regex]::Matches([IO.File]::ReadAllText((Sciezka $Projekt 'Config/DefaultScalability.ini')), '(?m)^(r\.[\w.]+)=') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique | Where-Object { $baza -notmatch ('(?m)^\s*' + [regex]::Escape($_) + '\s*=') })
            if ($obce.Count) { [void]$uwagi.Add("Ten Unreal może nie przyjąć ustawień jakości: $($obce -join ', '). Gdyby pakowanie zgłosiło błąd Scalability, usuń te wiersze z Unreal\Config\DefaultScalability.ini.") }
        } catch { }
    }
    if ($vs.Count) { Write-Host "  Visual C++   $($vs[0])" }
    foreach ($u in $uwagi) { Write-Host "  Uwaga: $u" -ForegroundColor Yellow }
    if ($braki.Count) {
        Write-Host ''
        Write-Host 'Zanim zacznę, trzeba coś uzupełnić:' -ForegroundColor Red
        $i = 0
        foreach ($b in $braki) { $i++; Write-Host "  $i. $($b[0])" -ForegroundColor White; foreach ($r in @($b | Select-Object -Skip 1)) { Write-Host "     $r" } }
        Write-Host ''
        Write-Host 'Nic nie zostało zmienione. Potem uruchom ZBUDUJ.bat jeszcze raz.'
        return $null
    }
    return $silnik
}

# ---------- uruchamianie programów ----------
function Get-Ogon([string]$plik, [int]$bajty = 6000) {
    # Koniec pliku, do którego ktoś jeszcze pisze
    try {
        $s = New-Object IO.FileStream $plik, ([IO.FileMode]::Open), ([IO.FileAccess]::Read), ([IO.FileShare]'ReadWrite,Delete')
        try { if ($s.Length -gt $bajty) { [void]$s.Seek(-$bajty, [IO.SeekOrigin]::End) }; return (New-Object IO.StreamReader $s, $Utf8).ReadToEnd() } finally { $s.Dispose() }
    } catch { return '' }
}

function Invoke-Program([string]$program, [string]$argumenty, [string]$log, [string]$folder = $Projekt) {
    # Zwraca kod wyjścia. Wynik idzie do pliku, na ekranie widać czas i ostatni wiersz.
    $e = [IO.Path]::ChangeExtension($log, '.err.log')
    if ($Windows -and $program -like '*.bat') { $argumenty = '/d /s /c ""{0}" {1}"' -f $program, $argumenty; $program = $env:ComSpec }
    Zapisz "> $program $argumenty"
    $od = Get-Date; $szer = 0; $ekran = $false
    try { $ekran = -not [Console]::IsOutputRedirected; $szer = [Console]::WindowWidth - 2 } catch { $ekran = $false }
    if ($szer -lt 40) { $szer = 78 }
    $p = Start-Process -FilePath $program -ArgumentList $argumenty -WorkingDirectory $folder -NoNewWindow -PassThru -RedirectStandardOutput $log -RedirectStandardError $e
    [void]$p.Handle       # bez tego PowerShell 5.1 gubi kod wyjścia
    $script:Teraz = $p
    $malo = $false; $dl = -1; $zmiana = Get-Date; $ogon = ''; $krok = 0
    while (-not $p.WaitForExit(500)) {
        $krok++
        if ($krok % 40 -eq 0) { $g = Get-WolneGB $Projekt; if ($g -ge 0 -and $g -lt 2 -and -not $malo) { $malo = $true; Write-Host ''; Pisz "     Uwaga: na dysku zostało $g GB. Zwolnij miejsce teraz, budowanie trwa dalej." 'Yellow' } }
        if ($krok % 4 -or -not $ekran) { continue }
        $n = 0; try { $n = (New-Object IO.FileInfo $log).Length } catch { }
        if ($n -ne $dl) {
            $dl = $n; $zmiana = Get-Date
            $ogon = @((Get-Ogon $log 2000) -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -Last 1) -join ''
            $ogon = ($ogon -replace '^\[[\d.:\-]+\]\[\s*\d+\]', '' -replace '\s+', ' ').Trim()
        }
        $cisza = (Get-Date) - $zmiana
        $t = '     {0}  {1}' -f (Czas ((Get-Date) - $od)), $(if ($cisza.TotalMinutes -ge 3) { "cisza od $([int]$cisza.TotalMinutes) min, to się zdarza przy shaderach" } else { $ogon })
        if ($t.Length -gt $szer) { $t = $t.Substring(0, $szer) }
        Write-Host ("`r" + $t.PadRight($szer)) -NoNewline -ForegroundColor DarkGray
    }
    $p.WaitForExit()
    $script:Teraz = $null
    if ($ekran) { Write-Host ("`r" + (' ' * $szer) + "`r") -NoNewline }
    $kod = $p.ExitCode
    if ($null -eq $kod) { $kod = 0 }
    Zapisz "  kod $kod po $(Czas ((Get-Date) - $od))"
    return [int]$kod
}

# ---------- wyjaśnianie błędów ----------
$BrakMiejsca = 'not enough space|No space left|disk full|LNK1180|LNK1140'
$Podpowiedzi = @(
    @('fatal error LNK1104|LNK1104: cannot open|being used by another process|Unable to build while Live Coding', 'Plik jest zajęty: zamknij grę i edytor Unreala, wyłącz na chwilę skaner antywirusowy dla folderu gry.'),
    @('C1060|C1076|C3859|paging file is too small|out of memory|Ran out of memory|OutOfMemory', 'Zabrakło pamięci. Zamknij przeglądarkę i inne programy, zostaw w Windows automatyczny plik stronicowania.'),
    @('NetFxSDK|\.NET Framework SDK', 'Brakuje .NET Framework SDK: Visual Studio Installer, Modyfikuj, Poszczególne składniki, „.NET Framework 4.8 SDK”.'),
    @('No valid Visual C\+\+ toolchain|Visual Studio .* must be installed|Visual C\+\+ .* toolchain|Unable to find valid .* toolchain|Platform Win64 is not a valid platform|SDK is not installed', 'Unreal nie widzi kompilatora: Visual Studio Installer, Modyfikuj, zaznacz programowanie aplikacji klasycznych w C++ (Desktop development with C++) i tworzenie gier w C++ (Game development with C++).'),
    @('path is too long|PathTooLong|exceeds? .*260|MAX_PATH|longer than', 'Ścieżki są za długie. Przenieś folder gry do C:\Gry\DrugieZycie.'),
    @('is denied|UnauthorizedAccess|Access denied', 'System nie pozwala zapisać pliku. Nie trzymaj gry w Program Files ani w OneDrive.'),
    @('built with a different engine version|Missing .*modules|could not be compiled', 'Zostały pliki po innej wersji silnika. Usuń foldery Unreal\Binaries i Unreal\Intermediate, potem zbuduj ponownie.'),
    @('LogPython: Error|Traceback \(most recent', 'Wyłożył się skrypt importu. To błąd w projekcie, nie w Twoim komputerze: zachowaj dziennik i zgłoś go.'),
    @('error C\d{4}:|error LNK2\d{3}', 'Kod gry nie pasuje do tej wersji Unreala. Spróbuj z inną (najlepiej 5.6): ZBUDUJ.bat -Unreal "folder z UE_5.6". Jeśli to nie pomoże, zachowaj dziennik i zgłoś go.'),
    @('D3D12|DXGI|GPU crash|Device Removed', 'Wyłożyła się karta graficzna. Zaktualizuj sterowniki.')
)
function Show-Blad($wyjatek) {
    $log = [string]$wyjatek.Data['log']; $tekst = ''
    Write-Host ''
    Pisz "Nie udało się: $($wyjatek.Message)" 'Red'
    if ($log) {
        $wiersze = @()
        foreach ($l in $log, ([IO.Path]::ChangeExtension($log, '.err.log'))) { if (Test-Path -LiteralPath $l) { $wiersze += @((Get-Ogon $l 4000000) -split "`r?`n") } }
        $wazne = @($wiersze | Where-Object { $_ -match '\berror\b|BŁĄD|BRAK |exception|traceback|fatal|\bERROR:|cannot open|not enough space|out of memory' -and $_ -notmatch 'NumUnusedShader|\b0 error|no error|errors?: 0|LogInit: Display: +-|error report|-[A-Za-z]*error' } | ForEach-Object { $_.Trim() } | Select-Object -Unique)
        if (-not $wazne.Count) { $wazne = @($wiersze | Where-Object { $_.Trim() }) }
        $wazne = @($wazne | Select-Object -Last 12)
        $tekst = $wazne -join "`n"
        if ($wazne.Count) { Write-Host '  Ostatnie ważne wiersze:' }
        foreach ($l in $wazne) { if ($l.Length -gt 400) { $l = $l.Substring(0, 400) + '...' }; Pisz "    $l" 'DarkYellow' }
    }
    $rady = @($wyjatek.Data['rady'] | Where-Object { $_ })
    foreach ($h in $Podpowiedzi) { if ("$tekst`n$($wyjatek.Message)" -match $h[0]) { $rady += $h[1] } }
    $g = Get-WolneGB $Projekt
    if (($g -ge 0 -and $g -lt 1.5) -or $tekst -match $BrakMiejsca) { $rady = @("Skończyło się miejsce na dysku, zostało $g GB. Zwolnij kilkanaście.") + $MiejsceRady + $rady }
    if ($rady.Count) { Write-Host ''; Write-Host '  Co zrobić:' -ForegroundColor White; foreach ($r in @($rady | Select-Object -Unique -First 4)) { Pisz "    $r" 'White' } }
    if ($log) { Write-Host ''; Pisz "  Cały dziennik: $log" }
    if (Test-Path -LiteralPath $Dziennik) { Write-Host '  Uruchom ZBUDUJ.bat jeszcze raz, a zacznie od tego kroku.' }
}

# ---------- kroki i wznawianie ----------
function Get-Odcisk([string[]]$co) {
    # Skrót nazw, rozmiarów i dat plików: czy coś się zmieniło od ostatniego razu
    $w = New-Object System.Collections.ArrayList
    foreach ($c in $co) {
        if (Test-Path -LiteralPath $c -PathType Leaf) { $i = New-Object IO.FileInfo $c; [void]$w.Add("$($i.FullName)|$($i.Length)|$($i.LastWriteTimeUtc.Ticks)") }
        elseif (Test-Path -LiteralPath $c) { foreach ($i in (New-Object IO.DirectoryInfo $c).GetFiles('*', 'AllDirectories')) { if ($i.FullName -notmatch '__pycache__') { [void]$w.Add("$($i.FullName)|$($i.Length)|$($i.LastWriteTimeUtc.Ticks)") } } }
        else { [void]$w.Add("$c|brak") }
    }
    $w.Sort()
    $h = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($h.ComputeHash($Utf8.GetBytes($w -join "`n"))) -replace '-', '').Substring(0, 24) } finally { $h.Dispose() }
}
function Read-Stan { $s = @{}; if (-not $OdNowa -and (Test-Path -LiteralPath $PlikStanu)) { try { $j = [IO.File]::ReadAllText($PlikStanu) | ConvertFrom-Json; foreach ($p in $j.PSObject.Properties) { $s[$p.Name] = [string]$p.Value } } catch { } }; return $s }
function Save-Stan { [IO.File]::WriteAllText($PlikStanu, ($script:Stan | ConvertTo-Json), $Utf8) }

function Invoke-Krok([string]$id, [string]$nazwa, [string[]]$wejscia, [scriptblock]$wynik, [scriptblock]$praca) {
    $script:Numer++
    $n = "[$script:Numer/$script:Ile] $nazwa"
    $klucz = "$script:Lancuch|$(Get-Odcisk $wejscia)"
    if ($script:Stan[$id] -eq $klucz -and (& $wynik)) { Pisz "$n   już zrobione" 'DarkGray'; $script:Lancuch = Get-Lancuch $klucz; return }
    Pisz $n 'Cyan'
    # od tego miejsca wcześniejszy wynik tego i następnych kroków jest nieważny
    [void]$script:Stan.Remove($id); Save-Stan
    $od = Get-Date
    & $praca
    if (-not (& $wynik)) { Stop-Budowe "krok ""$nazwa"" skończył się, ale nie ma jego wyniku." @() $script:OstatniLog }
    $klucz = "$script:Lancuch|$(Get-Odcisk $wejscia)"
    if ($script:Niepelny) { $script:Niepelny = $false } else { $script:Stan[$id] = $klucz; Save-Stan }
    $script:Lancuch = Get-Lancuch $klucz
    Pisz "     gotowe, $(Czas ((Get-Date) - $od))" 'Green'
}
function Get-Lancuch([string]$t) { $h = [Security.Cryptography.SHA256]::Create(); try { return ([BitConverter]::ToString($h.ComputeHash($Utf8.GetBytes($t))) -replace '-', '').Substring(0, 24) } finally { $h.Dispose() } }

# ---------- właściwa praca ----------
function Set-Silnik($s) {
    # Wpisuje do .uproject znalezioną wersję, żeby dwuklik na projekcie otwierał ten sam silnik
    if (-not $s.ZLaunchera) { return }
    $t = [IO.File]::ReadAllText($Plik)
    $n = [regex]::Replace($t, '("EngineAssociation"\s*:\s*")[^"]*(")', ('${1}' + $s.Krotko + '${2}'))
    if ($n -cne $t) { [IO.File]::WriteAllText($Plik, $n, $Utf8) }
}

function Get-Zasoby {
    # Liczba i łączny rozmiar zasobów: miara postępu importu
    $n = 0; $r = [long]0
    foreach ($i in (New-Object IO.DirectoryInfo (Sciezka $Projekt 'Content')).GetFiles('*.*', 'AllDirectories')) { if ($i.Extension -eq '.uasset' -or $i.Extension -eq '.umap') { $n++; $r += $i.Length } }
    return "$n plików, $([Math]::Round($r / 1MB, 1)) MB"
}

function Invoke-Import {
    # importuj.py robi całość: tekstury, materiały, dźwięki, siatki i poziom. Pomija to, co już gotowe, a pierwszy wiersz
    # Saved/DzImport/wynik.txt mówi, jak poszło: OK, DALEJ (mało pamięci, potrzebny świeży edytor), BRAKI albo PRZERWANE.
    $skrypt = Sciezka $Projekt 'Skrypty/importuj.py'
    $pw = Sciezka $Projekt 'Saved/DzImport/wynik.txt'; $ps = Sciezka $Projekt 'Saved/DzImport/stan.json'
    # Unreal źle rozbiera -script ze spacją, wtedy podajemy samą nazwę: znajdzie ją przez UE_PYTHONPATH
    $jak = if ($skrypt.Contains(' ')) { 'importuj.py' } else { $skrypt.Replace('\', '/') }
    $zmieniono = $false; $bez = 0; $raz = 0
    while ($true) {
        $raz++
        $log = Sciezka $Dziennik "3-import-$raz.log"; $script:OstatniLog = $log
        if (Test-Path -LiteralPath $pw) { Remove-Item -LiteralPath $pw -Force }
        $przed = "$(Get-Zasoby) $(Get-Odcisk @($ps))"
        $kod = Invoke-Program (Sciezka $Silnik.Folder 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') ('"{0}" -run=pythonscript -script="{1}" -unattended -nopause -nosplash -stdout -FullStdOutLogOutput -UTF8Output {2}' -f $Plik, $jak, $script:Shadery) $log
        $wynik = @(); if (Test-Path -LiteralPath $pw) { $wynik = @([IO.File]::ReadAllText($pw) -split "`r?`n" | Where-Object { $_.Trim() }) }
        if (-not $wynik.Count -and -not $zmieniono) {
            # skrypt nawet nie ruszył: druga forma ścieżki
            $zmieniono = $true
            $jak = if ($jak.Contains('/')) { 'importuj.py' } else { $skrypt.Replace('\', '/') }
            continue
        }
        $stan = if ($wynik.Count) { ($wynik[0] -split '[\s:]')[0] } else { 'BRAK' }
        # Kod wyjścia się nie liczy: Unreal zwraca 1 także po zwykłych ostrzeżeniach innych modułów
        if ($stan -eq 'OK') { Pisz "     $(Get-Zasoby)"; return }
        if ("$(Get-Zasoby) $(Get-Odcisk @($ps))" -ne $przed) { $bez = 0 } else { $bez++ }
        if ($stan -eq 'BRAKI' -and $bez -ge 1) {
            $lista = @($wynik | Select-Object -Skip 1)
            foreach ($l in @($lista | Select-Object -First 10)) { Pisz "     $l" 'Yellow' }
            # kilka brakujących ozdób nie przekreśla gry, ale następnym razem spróbujemy znowu
            if ($lista.Count -le 10 -and (Test-Path -LiteralPath (Sciezka $Projekt 'Content/Mapy/Lombard.umap'))) { $script:Niepelny = $true; Pisz '     To drobne braki, buduję dalej bez nich.' 'Yellow'; return }
            Stop-Budowe "nie wczytało się $($lista.Count) zasobów gry." @('To błąd w projekcie, nie w Twoim komputerze: zachowaj dziennik i zgłoś go.') $log
        }
        if ($bez -ge 2 -or $raz -ge 25) { Stop-Budowe "import zasobów stanął ($stan, kod $kod)." @() $log }
        Pisz $(if ($stan -eq 'DALEJ') { "     część gotowa ($(Get-Zasoby)), otwieram Unreala od nowa, żeby zwolnić pamięć" } else { "     import przerwany, jest $(Get-Zasoby), próbuję dalej" }) 'DarkGray'
    }
}

function Save-UstawieniaUbt {
    # Ile plików kompilować naraz, według pamięci. Dotyczy tylko tej gry, leży w Saved projektu
    $ubt = Sciezka $Projekt 'Saved/UnrealBuildTool'
    [void][IO.Directory]::CreateDirectory($ubt)
    [IO.File]::WriteAllText((Sciezka $ubt 'BuildConfiguration.xml'), "<?xml version=""1.0"" encoding=""utf-8"" ?>`r`n<Configuration xmlns=""https://www.unrealengine.com/BuildConfiguration"">`r`n  <BuildConfiguration><MaxParallelActions>$($Razem.Kod)</MaxParallelActions></BuildConfiguration>`r`n</Configuration>`r`n", $Utf8)
}

function Get-Rozmiar([string[]]$co) {
    $r = [long]0
    foreach ($p in $co) { if (Test-Path -LiteralPath $p) { foreach ($i in (New-Object IO.DirectoryInfo $p).GetFiles('*', 'AllDirectories')) { $r += $i.Length } } }
    return $r
}
function Remove-Robocze([string[]]$co) {
    foreach ($c in $co) { $p = Sciezka $Projekt $c; if (Test-Path -LiteralPath $p) { try { Remove-Item -LiteralPath $p -Recurse -Force } catch { Zapisz "nie usunięto $c`: $($_.Exception.Message)" } } }
}
function Clear-Robocze {
    # Tylko pliki pośrednie tego projektu. Zostają: gotowa gra, zaimportowane zasoby i biblioteki edytora
    $co = 'Intermediate', 'DerivedDataCache', 'Saved/Cooked', 'Saved/StagedBuilds', 'Saved/Shaders'
    $r = Get-Rozmiar @($co | ForEach-Object { Sciezka $Projekt $_ })
    if ($r -lt 100MB) { return }
    $gb = [Math]::Round($r / 1GB, 1); $tak = [bool]$Sprzatnij
    if (-not $tak) {
        $pytaj = $false; try { $pytaj = -not [Console]::IsInputRedirected } catch { }
        if (-not $pytaj) { return }
        Write-Host ''
        Write-Host "Pliki robocze zajmują $gb GB. Do grania nie są potrzebne, przyspieszają tylko następne budowanie."
        $tak = (Read-Host 'Usunąć je? Wpisz T albo N') -match '^\s*[tTyY]'
    }
    if ($tak) { Remove-Robocze $co; Pisz "Usunięte pliki robocze, $gb GB." 'Green' }
}

function Start-Budowa {
    $script:Ile = if ($Edytor) { 3 } else { 5 }
    $env:PYTHONUTF8 = '1'; $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:UE_PYTHONPATH = Sciezka $Projekt 'Skrypty'
    $dane = Sciezka $Gra 'dane'; $import = Sciezka $Projekt 'Import'; $skrypty = Sciezka $Projekt 'Skrypty'
    # pamięć podręczna w folderze gry, żeby dało się ją posprzątać razem z resztą
    [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath', (Sciezka $Projekt 'DerivedDataCache'), 'Process')
    Save-UstawieniaUbt
    $watki = [Math]::Max(1, $Komputer.Watki); $wolneW = [Math]::Max(1, $watki - $Razem.Shadery)
    $script:Shadery = '-ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads={0},[DevOptions.Shaders]:PercentageUnusedShaderCompilingThreads={1}' -f $wolneW, [int][Math]::Min(95, [Math]::Ceiling(100 * $wolneW / $watki))
    Pisz "Naraz do $($Razem.Kod) plików kodu i do $($Razem.Shadery) shaderów (według pamięci i procesora)." 'DarkGray'
    $script:Lancuch = Get-Lancuch "$($Silnik.Folder)|$($Silnik.Wersja)"
    $s = $Silnik.Folder

    Invoke-Krok 'dane' 'Dane gry' @($dane, $import, (Sciezka $skrypty 'przygotuj.py')) { Test-Path -LiteralPath (Sciezka $Projekt 'Content/Dane/gra.json') } {
        $script:OstatniLog = Sciezka $Dziennik '1-dane.log'
        $kod = Invoke-Program (Sciezka $s 'Engine/Binaries/ThirdParty/Python3/Win64/python.exe') ('"{0}"' -f (Sciezka $skrypty 'przygotuj.py')) $script:OstatniLog
        if ($kod -ne 0) { Stop-Budowe "nie przygotowały się dane gry, kod $kod." @() $script:OstatniLog }
    }

    Invoke-Krok 'kod' 'Kompilacja gry (za pierwszym razem długo)' @((Sciezka $Projekt 'Source'), $Plik) { Test-Path -LiteralPath (Sciezka $Projekt 'Binaries/Win64/UnrealEditor-DrugieZycie.dll') } {
        $script:OstatniLog = Sciezka $Dziennik '2-kompilacja.log'
        $kod = Invoke-Program (Sciezka $s 'Engine/Build/BatchFiles/Build.bat') ('DrugieZycieEditor Win64 Development -Project="{0}" -WaitMutex' -f $Plik) $script:OstatniLog
        if ($kod -ne 0) { Stop-Budowe "gra się nie skompilowała, kod $kod." @() $script:OstatniLog }
    }

    Invoke-Krok 'import' 'Modele, tekstury i lombard (za pierwszym razem długo)' @($import, $dane, $skrypty) { Test-Path -LiteralPath (Sciezka $Projekt 'Content/Mapy/Lombard.umap') } {
        Invoke-Import
    }

    if ($Edytor) {
        Pisz 'Otwieram edytor. Pierwsze otwarcie trwa kilka minut.' 'Green'
        Start-Process -FilePath (Sciezka $s 'Engine/Binaries/Win64/UnrealEditor.exe') -ArgumentList ('"{0}"' -f $Plik)
        return
    }

    $exe = Sciezka $Paczka 'DrugieZycie.exe'
    Invoke-Krok 'paczka' 'Gotowa gra (za pierwszym razem długo)' @((Sciezka $Projekt 'Source'), (Sciezka $Projekt 'Config'), (Sciezka $Projekt 'Content'), (Sciezka $Projekt 'Build/Windows/Application.ico'), $Plik, (Sciezka $PSScriptRoot 'gra'), (Sciezka $PSScriptRoot 'skrot.ps1')) { Test-Path -LiteralPath $exe } {
        $script:OstatniLog = Sciezka $Dziennik '4-paczka.log'
        $nowe = Sciezka $Gotowe 'Nowe'
        if (Test-Path -LiteralPath $nowe) { Remove-Item -LiteralPath $nowe -Recurse -Force }
        $kod = Invoke-Program (Sciezka $s 'Engine/Build/BatchFiles/RunUAT.bat') ('BuildCookRun -project="{0}" -noP4 -unattended -utf8output -platform=Win64 -clientconfig=Shipping -build -nocompileeditor -skipbuildeditor -cook -stage -pak -iostore -compressed -prereqs -nodebuginfo -archive -archivedirectory="{1}" -AdditionalCookerOptions="{2}"' -f $Plik, $nowe, $script:Shadery) $script:OstatniLog
        $nw = Sciezka $nowe 'Windows'
        if ($kod -ne 0) { Stop-Budowe "nie udało się złożyć gotowej gry, kod $kod." @() $script:OstatniLog }
        if (-not (Test-Path -LiteralPath (Sciezka $nw 'DrugieZycie.exe'))) { Stop-Budowe 'Unreal skończył bez błędu, ale nie ma pliku DrugieZycie.exe.' @() $script:OstatniLog }
        Remove-Robocze @('Saved/StagedBuilds')      # druga kopia tego samego
        # wszystko, czego trzeba na komputerze bez Unreala: ikona, instrukcja i skrót
        [void][IO.Directory]::CreateDirectory((Sciezka $nw 'narzedzia'))
        Copy-Item -LiteralPath (Sciezka $PSScriptRoot 'skrot.ps1') -Destination (Sciezka $nw 'narzedzia/skrot.ps1')
        foreach ($n in 'ZROB_SKROT.bat', 'CZYTAJ.txt') { Copy-Item -LiteralPath (Sciezka $PSScriptRoot "gra/$n") -Destination (Sciezka $nw $n) }
        Copy-Item -LiteralPath (Sciezka $Projekt 'Build/Windows/Application.ico') -Destination (Sciezka $nw 'DrugieZycie.ico')
        # stara gra znika dopiero, gdy nowa jest gotowa
        try { if (Test-Path -LiteralPath $Paczka) { Remove-Item -LiteralPath $Paczka -Recurse -Force }; Move-Item -LiteralPath $nw -Destination $Paczka; Remove-Item -LiteralPath $nowe -Recurse -Force }
        catch { Stop-Budowe "nie można podmienić starej wersji gry: $($_.Exception.Message)" @('Wyjdź z gry, zamknij okna z folderem Unreal\Gotowe i uruchom ZBUDUJ.bat jeszcze raz.') }
    }

    $script:Numer++
    Pisz "[$script:Numer/$script:Ile] Skrót na pulpicie" 'Cyan'
    try { $skrot = & (Sciezka $PSScriptRoot 'skrot.ps1') -Cel $exe -Ikona (Sciezka $Paczka 'DrugieZycie.ico') }
    catch { Stop-Budowe "gra jest gotowa, ale skrót się nie utworzył: $($_.Exception.Message)" @("Uruchamiaj ją stąd: $exe") }
    Pisz "     $skrot" 'Green'
    Write-Host ''
    Pisz "Gotowe po $(Czas ((Get-Date) - $Start)). Gra czeka na pulpicie." 'Green'
    Write-Host ''
    Pisz "Żeby grać na innym komputerze, skopiuj tam cały ten folder ($([Math]::Max(1, [Math]::Round((Get-Rozmiar @($Paczka)) / 1MB))) MB):" 'White'
    Pisz "  $Paczka" 'White'
    Pisz '  i kliknij w nim dwa razy ZROB_SKROT.bat. Unreal nie jest tam potrzebny.' 'White'
    Clear-Robocze
}

# ---------- początek ----------
$Start = Get-Date
$kodKoncowy = 1
$mutex = $null
try {
    Write-Host ''
    Write-Host 'Drugie Życie' -ForegroundColor Yellow
    Write-Host 'Sprawdzam komputer'
    $Komputer = Get-Podzespoly
    $Razem = Get-Rownolegle $Komputer
    $Silnik = Test-Komputer
    if (-not $Silnik) { $kodKoncowy = 2 }
    elseif ($TylkoSprawdz) { Write-Host "$(Get-Werdykt $script:Ocena) Programy są, można uruchomić ZBUDUJ.bat." -ForegroundColor Green; $kodKoncowy = 0 }
    else {
        $mutex = New-Object Threading.Mutex $false, 'DrugieZycieBudowanie'
        $wolny = $false
        try { $wolny = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $wolny = $true }
        if (-not $wolny) { $mutex.Dispose(); $mutex = $null; throw (New-Object Exception 'budowanie już trwa w drugim oknie.') }
        [void][IO.Directory]::CreateDirectory($Dziennik)
        Zapisz "---- start, Unreal $($Silnik.Wersja) w $($Silnik.Folder)"
        $script:OstatniLog = ''
        $script:Stan = Read-Stan
        Set-Silnik $Silnik
        Write-Host ''
        if (-not $script:Stan.Count) { Write-Host 'Pierwsze budowanie może potrwać kilka godzin. Wyłącz usypianie, laptop podłącz do zasilacza, okno zostaw otwarte.'; Write-Host '' }
        Start-Budowa
        $kodKoncowy = 0
    }
}
catch {
    $w = $_.Exception
    if (-not $w.Data.Contains('nasz')) { Zapisz "$($_.ScriptStackTrace)" }
    Show-Blad $w
}
finally {
    # Ctrl+C: nie zostawiaj działającego Unreala
    if ($script:Teraz -and -not $script:Teraz.HasExited) { if ($Windows) { & "$env:SystemRoot\System32\taskkill.exe" /T /F /PID $script:Teraz.Id 2>&1 | Out-Null } else { $script:Teraz.Kill() } }
    if ($mutex) { try { $mutex.ReleaseMutex() } catch { }; $mutex.Dispose() }
}
exit $kodKoncowy
