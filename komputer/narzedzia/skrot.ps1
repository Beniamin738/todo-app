<#
  Skrót „Drugie Życie” na pulpicie bieżącego użytkownika. Bez praw administratora.
    skrot.ps1 -Cel "...\DrugieZycie.exe" [-Ikona "...\DrugieZycie.ico"]
    skrot.ps1 -Usun
#>
param([string]$Cel = '', [string]$Ikona = '', [switch]$Usun)
$ErrorActionPreference = 'Stop'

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
