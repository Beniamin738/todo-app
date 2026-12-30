<#
  Skrót „Drugie Życie” na pulpicie bieżącego użytkownika. Bez praw administratora.
    skrot.ps1 -Cel "...\DrugieZycie.exe" [-Ikona "...\DrugieZycie.ico"]
    skrot.ps1 -Usun
    skrot.ps1 -Gracz          wołane przez ZROB_SKROT.bat z folderu gry, który ktoś przeniósł na swój komputer
#>
param([string]$Cel = '', [string]$Ikona = '', [switch]$Usun, [switch]$Gracz)
$ErrorActionPreference = 'Stop'

if ($Gracz) {
    try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
    $gra = [IO.Path]::GetFullPath([IO.Path]::Combine($PSScriptRoot, '..'))
    $exe = [IO.Path]::Combine($gra, 'DrugieZycie.exe')
    Write-Host ''
    if (-not (Test-Path -LiteralPath $exe) -or -not (Test-Path -LiteralPath ([IO.Path]::Combine($gra, 'DrugieZycie')))) {
        Write-Host 'Obok nie ma całej gry. Skopiuj cały folder „Drugie Życie”, nie pojedyncze pliki, i wypakuj go, jeśli jest w archiwum zip.' -ForegroundColor Red
        exit 2
    }
    $kod = 0
    try { $s = & $PSCommandPath -Cel $exe -Ikona ([IO.Path]::Combine($gra, 'DrugieZycie.ico')); Write-Host "Skrót jest na pulpicie: $s" -ForegroundColor Green }
    catch { $kod = 1; Write-Host "Skrót się nie utworzył: $($_.Exception.Message)" -ForegroundColor Red; Write-Host "Grę uruchomisz też stąd: $exe" }
    # biblioteki Visual C++, bez których Windows nie uruchomi żadnej gry z Unreala
    $sys = [Environment]::GetFolderPath('System'); $brak = @('vcruntime140.dll', 'vcruntime140_1.dll', 'msvcp140.dll' | Where-Object { -not (Test-Path -LiteralPath ([IO.Path]::Combine($sys, $_))) })
    if ($brak.Count) {
        Write-Host ''
        Write-Host 'Na tym komputerze brakuje bibliotek Visual C++, bez nich gra nie ruszy.' -ForegroundColor Yellow
        $red = [IO.Path]::Combine($gra, 'Engine', 'Extras'); $inst = @()
        if (Test-Path -LiteralPath $red) { $inst = @(Get-ChildItem -LiteralPath $red -Recurse -Filter '*.exe' | Sort-Object { $_.Name -notlike '*Prereq*' }) }
        if ($inst.Count) { Write-Host 'Kliknij dwa razy ten plik i zgódź się na instalację:'; Write-Host "  $($inst[0].FullName)" }
        else { Write-Host 'Pobierz je od Microsoftu i zainstaluj: https://aka.ms/vs/17/release/vc_redist.x64.exe' }
        Write-Host 'Windows zapyta o zgodę administratora, to normalne przy tych bibliotekach.'
    }
    # Laptop z dwiema kartami: Windows potrafi wybrać słabszą. Zapis tylko po „T”, tylko dla plików tej gry
    Write-Host ''
    Write-Host 'Komputer ma dwie karty graficzne? Windows może zawsze uruchamiać tę grę na mocniejszej.'
    Write-Host 'To jedno ustawienie Twojego konta, tylko dla tej gry. Cofniesz je: Ustawienia, System, Ekran, Grafika.'
    $pytaj = $true; try { $pytaj = -not [Console]::IsInputRedirected } catch { }
    if ($pytaj -and (Read-Host 'Ustawić „wysoką wydajność”? T albo N, sam Enter to N') -match '^\s*[tTyY]') {
        try {
            $klucz = 'HKEY_CURRENT_USER\Software\Microsoft\DirectX\UserGpuPreferences'
            foreach ($p in $exe, [IO.Path]::Combine($gra, 'DrugieZycie', 'Binaries', 'Win64', 'DrugieZycie-Win64-Shipping.exe')) {
                if (-not (Test-Path -LiteralPath $p)) { continue }
                $inne = ([string][Microsoft.Win32.Registry]::GetValue($klucz, $p, '')) -replace 'GpuPreference=\d+;?', ''
                [Microsoft.Win32.Registry]::SetValue($klucz, $p, ($inne + 'GpuPreference=2;'))
            }
            Write-Host 'Ustawione.' -ForegroundColor Green
        } catch { Write-Host "Nie udało się: $($_.Exception.Message) Zrób to ręcznie, opis jest w CZYTAJ.txt." -ForegroundColor Yellow }
    } else { Write-Host 'Bez zmian.' }
    Write-Host ''
    Write-Host 'Nie przenoś teraz folderu gry. Jeśli musisz, uruchom potem ZROB_SKROT.bat jeszcze raz.'
    exit $kod
}

# GetFolderPath zna przeniesiony pulpit, także ten w OneDrive
$pulpit = [Environment]::GetFolderPath('Desktop')
if (-not $pulpit -or -not (Test-Path -LiteralPath $pulpit)) { throw 'nie widzę folderu pulpitu.' }
$skrot = [IO.Path]::Combine($pulpit, 'Drugie Życie.lnk')
if ($Usun) { if (Test-Path -LiteralPath $skrot) { Remove-Item -LiteralPath $skrot -Force; "Usunięty: $skrot" } else { 'Skrótu nie ma.' }; return }
if (-not $Cel -or -not (Test-Path -LiteralPath $Cel)) { throw "nie ma pliku gry: $Cel" }
if (-not $Ikona -or -not (Test-Path -LiteralPath $Ikona)) { $Ikona = $Cel }
$folder = [IO.Path]::GetDirectoryName($Cel)
$opis = 'Lombard, noc i zepsute rzeczy'

# WScript.Shell gubi litery spoza strony kodowej Windows (np. „Ż” w angielskim systemie),
# dlatego zapisuje pod prostą nazwą, a skrypt sprawdza, co zapisał, i dopiero zmienia nazwę.
$tymcz = [IO.Path]::Combine($pulpit, 'DrugieZycie-tymczasowy.lnk')
$dobrze = $false
try {
    $sh = New-Object -ComObject WScript.Shell
    $s = $sh.CreateShortcut($tymcz)
    $s.TargetPath = $Cel; $s.WorkingDirectory = $folder; $s.IconLocation = "$Ikona,0"; $s.Description = $opis
    $s.Save()
    $c = $sh.CreateShortcut($tymcz)
    $dobrze = ($c.TargetPath -eq $Cel) -and ($c.IconLocation -eq "$Ikona,0")
} catch { $dobrze = $false }

if (-not $dobrze) {
    # Droga zapasowa: to samo przez interfejs powłoki, który zna wszystkie litery
    Add-Type -TypeDefinition @'
using System; using System.Text; using System.Runtime.InteropServices; using System.Runtime.InteropServices.ComTypes;
public static class DzSkrot {
  [ComImport, Guid("00021401-0000-0000-C000-000000000046")] class ShellLink {}
  [ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")]
  interface IShellLinkW {
    void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder f, int n, IntPtr d, uint g);
    void GetIDList(out IntPtr p); void SetIDList(IntPtr p);
    void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n);
    void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string s);
    void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n);
    void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string s);
    void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n);
    void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string s);
    void GetHotkey(out short k); void SetHotkey(short k);
    void GetShowCmd(out int c); void SetShowCmd(int c);
    void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n, out int i);
    void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string s, int i);
    void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string s, uint r);
    void Resolve(IntPtr h, uint f);
    void SetPath([MarshalAs(UnmanagedType.LPWStr)] string s);
  }
  public static void Zapisz(string plik, string cel, string folder, string ikona, string opis) {
    IShellLinkW l = (IShellLinkW)new ShellLink();
    l.SetPath(cel); l.SetWorkingDirectory(folder); l.SetIconLocation(ikona, 0); l.SetDescription(opis);
    ((IPersistFile)l).Save(plik, true);
  }
}
'@
    [DzSkrot]::Zapisz($tymcz, $Cel, $folder, $Ikona, $opis)
}
if (-not (Test-Path -LiteralPath $tymcz)) { throw 'Windows nie zapisał skrótu.' }
if (Test-Path -LiteralPath $skrot) { Remove-Item -LiteralPath $skrot -Force }
[IO.File]::Move($tymcz, $skrot)
$skrot
