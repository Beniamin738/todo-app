<#
  Co to za komputer i czy wystarczy na „Drugie Życie”. Niczego nie zmienia.
  zbuduj.ps1 bierze stąd funkcje. SPRAWDZ_KOMPUTER.bat uruchamia to z -Raport: wynik na ekran i do pliku,
  bez nazwy użytkownika, nazwy komputera i ścieżek.
#>
param([switch]$Raport)
$Windows = $env:OS -eq 'Windows_NT'
function Sciezka([string]$a, [string]$b) { return [IO.Path]::GetFullPath([IO.Path]::Combine($a, $b)) }

# ---------- szukanie Unreala ----------
function Get-Silnik([string]$folder) {
    # Opis silnika z folderu albo $null, gdy to nie jest kompletny Unreal
    if (-not $folder) { return $null }
    try { $folder = [IO.Path]::GetFullPath($folder.Trim().Trim('"')).TrimEnd('\', '/') } catch { return $null }
    if ((Split-Path $folder -Leaf) -eq 'Engine') { $folder = Split-Path $folder -Parent }
    $w = Sciezka $folder 'Engine/Build/Build.version'
    if (-not (Test-Path -LiteralPath $w)) { return $null }
    if (-not (Test-Path -LiteralPath (Sciezka $folder 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'))) { return $null }
    try { $v = [IO.File]::ReadAllText($w) | ConvertFrom-Json } catch { return $null }
    return New-Object PSObject -Property @{
        Folder = $folder; Wersja = New-Object Version ([int]$v.MajorVersion), ([int]$v.MinorVersion), ([int]$v.PatchVersion)
        Krotko = ('{0}.{1}' -f $v.MajorVersion, $v.MinorVersion)
        ZLaunchera = (Test-Path -LiteralPath (Sciezka $folder 'Engine/Build/InstalledBuild.txt'))
    }
}

function Find-Silniki {
    $f = New-Object System.Collections.ArrayList
    foreach ($k in 'HKLM:\SOFTWARE\EpicGames\Unreal Engine', 'HKLM:\SOFTWARE\WOW6432Node\EpicGames\Unreal Engine') {
        try { if (Test-Path $k) { foreach ($p in Get-ChildItem $k) { [void]$f.Add([string]$p.GetValue('InstalledDirectory')) } } } catch { }
    }
    try {
        $k = 'HKCU:\SOFTWARE\Epic Games\Unreal Engine\Builds'
        if (Test-Path $k) { $p = Get-Item $k; foreach ($n in $p.GetValueNames()) { [void]$f.Add([string]$p.GetValue($n)) } }
    } catch { }
    if ($env:ProgramData) {
        $d = Sciezka $env:ProgramData 'Epic/UnrealEngineLauncher/LauncherInstalled.dat'
        try { if (Test-Path -LiteralPath $d) { foreach ($p in ([IO.File]::ReadAllText($d) | ConvertFrom-Json).InstallationList) { if ($p.AppName -like 'UE_*') { [void]$f.Add([string]$p.InstallLocation) } } } } catch { }
    }
    if ($Windows) {
        foreach ($d in [IO.DriveInfo]::GetDrives()) {
            if ($d.DriveType -ne 'Fixed' -or -not $d.IsReady) { continue }
            foreach ($g in 'Program Files\Epic Games', 'Epic Games', 'Epic', 'Games\Epic Games', 'Gry\Epic Games', 'Unreal', 'UnrealEngine', 'Program Files\Epic') {
                $g = Sciezka $d.RootDirectory.FullName $g
                if (Test-Path -LiteralPath $g) { foreach ($p in Get-ChildItem -LiteralPath $g -Directory -Filter 'UE_*' -ErrorAction SilentlyContinue) { [void]$f.Add($p.FullName) } }
            }
        }
    }
    $juz = @{}
    foreach ($p in $f) { $s = Get-Silnik $p; if ($s -and -not $juz.ContainsKey($s.Folder.ToLowerInvariant())) { $juz[$s.Folder.ToLowerInvariant()] = 1; $s } }
}

function Get-VisualStudio {
    # Foldery Visual Studio 2022 lub nowszego z kompilatorem C++; $null, gdy nie ma nawet instalatora
    if (-not ${env:ProgramFiles(x86)}) { return $null }
    $vw = Sciezka ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
    if (-not (Test-Path -LiteralPath $vw)) { return $null }
    $w = @(); try { $w = @(& $vw -products * -version '[17.0,)' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath -utf8 2>$null | Where-Object { $_ }) } catch { }
    return , $w
}

# ---------- podzespoły ----------
function Get-WolneGB([string]$folder) { try { return [Math]::Round((New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($folder))).AvailableFreeSpace / 1GB, 1) } catch { return -1 } }

function Get-KlasaKarty([string]$n) {
    # Zgadywanka z nazwy: osobna, mocna / srednia / slaba zintegrowana, brak sterownika
    if ($n -match 'Microsoft Basic|Podstawowa karta') { return 'brak' }
    if ($n -match 'Radeon.*Vega (8|9|10|11) |Radeon (6[68]0|7[468]0|8[4-9]0)M|Iris.*Xe|Arc(\(TM\))? Graphics|Arc.*1[34]0[VT]|Radeon 80[56]0S') { return 'mocna' }
    if ($n -match 'NVIDIA|GeForce|Quadro|RTX|Radeon (\(TM\) )?(RX|Pro|R9)|Arc.*[AB]\d{3}') { return 'osobna' }
    if ($n -match 'UHD Graphics 7\d\d|Iris|Radeon.*Vega|Radeon ?(\(TM\) ?)?Graphics|Radeon 610M|Intel\(R\) Graphics|Adreno') { return 'srednia' }
    return 'slaba'
}

function Get-Podzespoly {
    $k = @{ Procesor = 'nieznany'; Rdzenie = 0; Watki = [Environment]::ProcessorCount; Pamiec = 0.0; Wolna = 0.0; System = 'nieznany'; Kompilacja = 0; Karty = @(); Ekran = ''; Dyski = @(); Dysk = '' }
    try { $p = @(Get-CimInstance Win32_Processor -ErrorAction Stop); $k.Procesor = ([string]$p[0].Name -replace '\s+', ' ').Trim(); foreach ($x in $p) { $k.Rdzenie += [int]$x.NumberOfCores } } catch { }
    try { $k.Pamiec = [double](Get-CimInstance Win32_ComputerSystem -ErrorAction Stop).TotalPhysicalMemory / 1GB } catch { }
    try {
        $o = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop
        $k.System = "$($o.Caption) $($o.OSArchitecture), kompilacja $($o.BuildNumber)" -replace '\s+', ' '; $k.Kompilacja = [int]$o.BuildNumber; $k.Wolna = [double]$o.FreePhysicalMemory / 1MB
    } catch { }
    try {
        foreach ($v in @(Get-CimInstance Win32_VideoController -ErrorAction Stop)) {
            if ($v.Name -match 'Remote|Virtual|Parsec|DisplayLink|Mirage') { continue }
            $k.Karty += New-Object PSObject -Property @{ Nazwa = [string]$v.Name; Sterownik = [string]$v.DriverVersion; Klasa = (Get-KlasaKarty ([string]$v.Name)) }
            if ($v.CurrentHorizontalResolution -and -not $k.Ekran) { $k.Ekran = "$($v.CurrentHorizontalResolution) x $($v.CurrentVerticalResolution)" }
        }
    } catch { }
    try {
        foreach ($d in [IO.DriveInfo]::GetDrives()) { if ("$($d.DriveType)" -eq 'Fixed' -and $d.IsReady -and ($d.Name -match '^[A-Z]:' -or -not $Windows)) { $k.Dyski += New-Object PSObject -Property @{ Nazwa = $d.Name.TrimEnd('\'); Wolne = [int][Math]::Floor($d.AvailableFreeSpace / 1GB); Razem = [int][Math]::Round($d.TotalSize / 1GB) } } }
    } catch { }
    try { $k.Dysk = @(Get-PhysicalDisk -ErrorAction Stop | ForEach-Object { "$($_.MediaType)" } | Where-Object { $_ -eq 'SSD' -or $_ -eq 'HDD' } | Select-Object -Unique) -join ' i ' } catch { }
    return $k
}

# Ile naraz kompilować: C++ bierze około 2 GB na proces, shadery trochę ponad 1 GB
function Get-Rownolegle($k) {
    $gb = if ($k.Pamiec -gt 0) { $k.Pamiec } else { 8 }
    $w = [Math]::Max(1, $k.Watki)
    return @{ Kod = [int][Math]::Max(1, [Math]::Min($w, [Math]::Floor(($gb - 3) / 2 + 0.2))); Shadery = [int][Math]::Max(1, [Math]::Min([Math]::Max(1, $w - 1), [Math]::Floor(($gb - 5) / 1.2))) }
}

function Get-Ocena($k) {
    # Pary (stopień, zdanie): 0 dobrze, 1 uwaga, 2 za mało
    $o = New-Object System.Collections.ArrayList
    if ($Windows -and -not [Environment]::Is64BitOperatingSystem) { [void]$o.Add(@(2, 'Windows jest 32-bitowy, a Unreal i gra potrzebują 64-bitowego.')) }
    if ($k.Kompilacja -and $k.Kompilacja -lt 19041) { [void]$o.Add(@(2, 'Windows jest za stary. Potrzebny Windows 10 w wersji 2004 albo nowszy.')) }
    if ($k.System -match 'ARM') { [void]$o.Add(@(1, 'Procesor ARM: Unreal działa tu tylko przez emulację, powoli i bez gwarancji.')) }

    if (-not $k.Pamiec) { [void]$o.Add(@(1, 'Nie udało się odczytać pamięci.')) }
    elseif ($k.Pamiec -lt 7) { [void]$o.Add(@(2, ('Pamięć: {0:N1} GB to za mało na budowanie w Unrealu, trzeba co najmniej 8, lepiej 16.' -f $k.Pamiec))) }
    elseif ($k.Pamiec -lt 13) { [void]$o.Add(@(1, ('Pamięć: {0:N1} GB. Da się zbudować, ale powoli. Zamknij wszystko inne, zwłaszcza przeglądarkę.' -f $k.Pamiec))) }
    else { [void]$o.Add(@(0, ('Pamięć: {0:N1} GB wystarczy.' -f $k.Pamiec))) }

    if ($k.Rdzenie -and $k.Rdzenie -lt 4) { [void]$o.Add(@(1, "Procesor ma mało rdzeni ($($k.Rdzenie)). Zbuduje, ale zostaw go na noc.")) }
    elseif ($k.Rdzenie) { [void]$o.Add(@(0, 'Procesor wystarczy.')) }

    $kl = @($k.Karty | ForEach-Object { $_.Klasa })
    if (-not $kl.Count) { [void]$o.Add(@(1, 'Nie udało się rozpoznać karty graficznej.')) }
    elseif ($kl -contains 'osobna') { [void]$o.Add(@(0, 'Grafika: osobna karta. Gra celuje tu w jakość Średnią i 60 klatek.')) }
    elseif ($kl -contains 'mocna') { [void]$o.Add(@(0, 'Grafika zintegrowana, z tych mocniejszych. Do grania na początek jakość Niska.')) }
    elseif ($kl -contains 'srednia') { [void]$o.Add(@(0, 'Grafika zintegrowana. Gra celuje tu w jakość Niską i około 30 klatek. Budowaniu to nie przeszkadza.')) }
    elseif ($kl -contains 'brak') { [void]$o.Add(@(1, 'Windows używa zastępczego sterownika grafiki. Zainstaluj sterownik producenta karty, bez niego gra nie ruszy.')) }
    else { [void]$o.Add(@(1, 'Grafika zintegrowana ze słabszych. Zbudować się da, granie tutaj może wymagać mniejszej rozdzielczości.')) }

    $naj = @($k.Dyski | Sort-Object Wolne -Descending)
    $trzeba = 20; $na = @('gra z plikami roboczymi 20')
    if (-not @(Find-Silniki | Where-Object { $_.Wersja -ge [Version]'5.4' }).Count) { $trzeba += 60; $na += 'Unreal 60' }
    if (-not @(Get-VisualStudio | Where-Object { $_ }).Count) { $trzeba += 15; $na += 'Visual Studio 15' }
    if ($naj.Count) {
        $suma = 0; foreach ($d in $naj) { $suma += $d.Wolne }
        $t = "Dysk: trzeba jeszcze około $trzeba GB ($($na -join ', ')), najwięcej wolnego: $($naj[0].Nazwa) $($naj[0].Wolne) GB."
        if ($naj[0].Wolne -ge $trzeba) { [void]$o.Add(@(0, $t)) }
        elseif ($suma -ge $trzeba) { [void]$o.Add(@(1, "$t Zmieści się, jeśli rozdzielisz to między dyski.")) }
        else { [void]$o.Add(@($(if ($suma -lt 0.6 * $trzeba) { 2 } else { 1 }), "$t Zwolnij miejsce albo wybierz mniejszą instalację, patrz CZYTAJ.md.")) }
    }
    if ($k.Dysk -eq 'HDD') { [void]$o.Add(@(1, 'Dysk talerzowy: budowanie potrwa dużo dłużej niż na SSD.')) }
    return , $o.ToArray()
}

function Get-OpisKomputera($k) {
    "System       $($k.System)"
    "Procesor     $($k.Procesor), rdzeni $($k.Rdzenie), wątków $($k.Watki)"
    'Pamięć       {0:N1} GB, wolne {1:N1} GB' -f $k.Pamiec, $k.Wolna
    foreach ($c in $k.Karty) { "Grafika      $($c.Nazwa), sterownik $($c.Sterownik)" }
    if ($k.Ekran) { "Ekran        $($k.Ekran)" }
    foreach ($d in $k.Dyski) { "Dysk $($d.Nazwa)      wolne $($d.Wolne) z $($d.Razem) GB" }
    if ($k.Dysk) { "Rodzaj dysku $($k.Dysk)" }
}
function Get-Werdykt($o) {
    $naj = 0; foreach ($x in $o) { if ($x[0] -gt $naj) { $naj = $x[0] } }
    return @('Ten komputer wystarczy.', 'Ten komputer powinien wystarczyć, z zastrzeżeniami wyżej.', 'Ten komputer w obecnym stanie nie wystarczy.')[$naj]
}

if ($Raport) {
    try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
    Write-Host ''; Write-Host 'Drugie Życie: sprawdzam, czy da się tu zbudować grę' -ForegroundColor Yellow
    $k = Get-Podzespoly; $o = Get-Ocena $k; $r = Get-Rownolegle $k
    $un = @(Find-Silniki | ForEach-Object { "$($_.Wersja)" }); $vs = Get-VisualStudio
    $w = @("Drugie Życie, sprawdzenie komputera, $(Get-Date -Format 'yyyy-MM-dd')", '') + @(Get-OpisKomputera $k)
    $w += "Unreal       $(if ($un.Count) { $un -join ', ' } else { 'nie ma' })"
    $w += "Visual C++   $(if (@($vs | Where-Object { $_ }).Count) { 'jest' } elseif ($null -eq $vs) { 'nie ma' } else { 'jest Visual Studio, ale bez C++' })"
    $w += ''
    foreach ($x in $o) { $w += "$(@('dobrze', 'uwaga ', 'ŹLE   ')[$x[0]])  $($x[1])" }
    $w += @('', (Get-Werdykt $o), 'Ocena grafiki i miejsca to szacunek, nie pomiar.', "Budowanie: naraz do $($r.Kod) plików kodu i do $($r.Shadery) shaderów.")
    foreach ($x in $w) { Write-Host $x -ForegroundColor $(if ($x -like 'ŹLE*') { 'Red' } elseif ($x -like 'uwaga*') { 'Yellow' } else { 'Gray' }) }
    $plik = Sciezka $PSScriptRoot '../MOJ_KOMPUTER.txt'
    try { [IO.File]::WriteAllText($plik, (($w -join "`r`n") + "`r`n"), (New-Object System.Text.UTF8Encoding $true)); Write-Host ''; Write-Host 'Zapisane w pliku MOJ_KOMPUTER.txt obok. Nie ma w nim nazwy użytkownika ani komputera.' -ForegroundColor Green }
    catch { Write-Host 'Nie udało się zapisać pliku obok, wynik jest tylko na ekranie.' -ForegroundColor Yellow }
}
