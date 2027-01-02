# Opens the simple image page; starts ComfyUI first if it is not running. ASCII only (PowerShell 5.1).
param([switch]$NoPage, [switch]$Hidden) # NoPage: the helper starts it without a window of the page
# The text window frightens people, and closing it ends mAIndory. So it goes on in a hidden one, which the helper can show; conhost, as Windows Terminal cannot be hidden
function Start-Hidden([bool]$quiet) { Start-Process conhost.exe -WindowStyle Hidden -ArgumentList "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Hidden$(if ($quiet) { ' -NoPage' })" }
if (-not $Hidden) { Start-Hidden $NoPage; exit }
$Host.UI.RawUI.WindowTitle = 'mAIndory program (keep open)'
$url = 'http://127.0.0.1:8188/extensions/mAIndory/index.html'
# the version suffix avoids a stale cached page
$open = $url + '?v=' + (Get-Item "$PSScriptRoot\ComfyUI\custom_nodes\mAIndory\web\index.html").LastWriteTime.Ticks
function Test-Page { try { (Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 3).StatusCode -eq 200 } catch { $false } }
Add-Type -Namespace KI -Name Win -MemberDefinition @"
[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindowEx(IntPtr parent, IntPtr after, string cls, string title);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr window, int command);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
[DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
"@
# Without the text window something has to tell that the click worked
if (-not $NoPage) {
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $splash = New-Object Windows.Forms.Form -Property @{ Text = 'mAIndory'; ControlBox = $false; FormBorderStyle = 'FixedDialog'; StartPosition = 'CenterScreen'; AutoSize = $true; AutoSizeMode = 'GrowAndShrink'; TopMost = $true
    Padding = New-Object Windows.Forms.Padding 24; Icon = New-Object Drawing.Icon "$PSScriptRoot\mAIndory.ico" }
  $splash.Controls.Add((New-Object Windows.Forms.Label -Property @{ Text = 'mAIndory is starting. This can take half a minute.'; AutoSize = $true; Dock = 'Fill'; Font = New-Object Drawing.Font 'Segoe UI', 12 }))
  $splash.Show(); $splash.TopMost = $false # in front, but it does not stay there
  [Windows.Forms.Application]::DoEvents()
}
# An error must be seen
function Show-Reason {
  if ($splash) { $splash.Close() }
  $window = [KI.Win]::GetConsoleWindow()
  [void][KI.Win]::ShowWindow($window, 1); [void][KI.Win]::SetForegroundWindow($window)
}
function Get-PageWindow {
  $w = [IntPtr]::Zero
  while (($w = [KI.Win]::FindWindowEx([IntPtr]::Zero, $w, 'Chrome_WidgetWin_1', 'mAIndory')) -ne [IntPtr]::Zero) { $w }
}
# always a new, maximized window without tabs and address bar; without Chrome and Edge the default browser decides
function Open-Page {
  $before = @(Get-PageWindow)
  $started = $false
  foreach ($browser in 'chrome', 'msedge') { try { Start-Process $browser -ArgumentList "--app=$open" -ErrorAction Stop; $started = $true; break } catch { } }
  if (-not $started) { Start-Process $open; return }
  # Chrome ignores --start-maximized while it is already running, so the new window is maximized from here
  foreach ($i in 1..50) {
    $new = @(Get-PageWindow | Where-Object { $_ -notin $before })
    if ($new) { $new | ForEach-Object { [void][KI.Win]::ShowWindow($_, 3) }; return }
    Start-Sleep -Milliseconds 200
  }
}
# Its icon next to the clock shows the text window; a second one ends by itself
if (-not $NoPage -and (Test-Path -LiteralPath "$PSScriptRoot\mAIndory Helfer.lnk")) { Start-Process "$PSScriptRoot\mAIndory Helfer.lnk" }
if (Test-Page) { if (-not $NoPage) { Open-Page }; exit }
Write-Host 'mAIndory is starting, please wait about half a minute ...'
Write-Host 'Keep this window open. It closes by itself as soon as you close mAIndory.' -ForegroundColor Yellow
$opened = $NoPage
while ($true) {
  # Also after a restart from the page, which may have changed them
  try {
    . "$PSScriptRoot\einstellungen.ps1"
    $ini = "$PSScriptRoot\mAIndory.ini"; $ownModels = "$PSScriptRoot\ComfyUI\models"
    $pictures = Get-Setting $ini 'Bilder'; $models = Get-Setting $ini 'Modelle'
    $missing = @{}
    if (-not $pictures) { $missing.Bilder = $pictures = "$PSScriptRoot\Bilder" }
    if (-not $models) { $missing.Modelle = $models = $ownModels }
    if ($missing.Count -or @('SkySend', 'Branch', 'Verschl\S*' | Where-Object { -not (Select-String -LiteralPath $ini -Pattern "^\s*$_\s*=" -Quiet) }).Count) { Set-Setting $ini $missing }
    # Optional, so a wrong address must not keep mAIndory from starting
    $share = "$(Get-Entry $ini 'SkySend')".TrimEnd('/')
    if ($share -and $share -notmatch '^https://[^\s"/?#]+(/[^\s"?#]*)?$') { Write-Host "mAIndory.ini: SkySend needs an address with https:// (not $share). Sharing is off." -ForegroundColor Yellow; $share = '' }
    $env:MAINDORY_SKYSEND = $share
    $branch = "$(Get-Entry $ini 'Branch')".ToLower()
    if ($branch -notin '', 'main', 'dev') { Write-Host "mAIndory.ini: Branch can only be main or dev (not $branch). Using main." -ForegroundColor Yellow }
    $env:MAINDORY_BRANCH = if ($branch -eq 'dev') { 'dev' } else { 'main' }
    # ComfyUI's CUDA graphs for Krea 2 and Qwen Image 2.1; still new there, so only on request
    $turbo = if ("$(Get-Entry $ini 'Turbo')" -in 'an', 'ein', 'ja') { ' --fast diffusion_graphs' } else { '' }
    # GB of memory to keep free. By default ComfyUI forgets everything of the last job; the page reads all texts of a series in advance and needs them kept
    $cache = ' --cache-ram 3 6'
    [void](New-Item -ItemType Directory -Force $pictures -ErrorAction Stop)
    $extra = ''
    if ($models -ne $ownModels) {
      if (-not (Test-Path -LiteralPath $models)) { throw "The models folder from mAIndory.ini is missing: $models" }
      # ComfyUI reads further model folders from such a file; its own folder stays in use
      $yaml = "$PSScriptRoot\modellordner.yaml"
      $kinds = 'background_removal', 'checkpoints', 'diffusion_models', 'loras', 'text_encoders', 'upscale_models', 'vae', 'vae_approx'
      [IO.File]::WriteAllText($yaml, "mAIndory:`n  base_path: '$($models.Replace("'", "''"))'`n" + (($kinds | ForEach-Object { "  ${_}: $_`n" }) -join ''))
      $extra = " --extra-model-paths-config `"$yaml`""
    }
  } catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    Show-Reason
    Read-Host 'Press Enter to close'
    exit 1
  }
  # Messages and progress bars go straight to this window
  $p = Start-Process "$PSScriptRoot\python_embeded\python.exe" -WorkingDirectory $PSScriptRoot -NoNewWindow -PassThru -ArgumentList "-s ComfyUI\main.py --windows-standalone-build --disable-auto-launch --offline --listen 127.0.0.1 --port 8188 --output-directory `"$pictures`"$extra$turbo$cache"
  $null = $p.Handle # keeps the exit code readable after the end
  $end = (Get-Date).AddMinutes(3)
  while (-not (Test-Page)) {
    if ($p.HasExited -or (Get-Date) -gt $end) {
      Write-Host 'The start failed, see the messages above.' -ForegroundColor Red
      if (-not $p.HasExited) { taskkill /PID $p.Id /T /F | Out-Null }
      Show-Reason
      Read-Host 'Press Enter to close'
      exit 1
    }
    if ($splash) { [Windows.Forms.Application]::DoEvents() }
    Start-Sleep 1
  }
  Write-Host 'Ready.' -ForegroundColor Green
  if (-not $opened) { Open-Page; $splash.Close(); $opened = $true }
  $p.WaitForExit()
  if ($p.ExitCode -eq 76) { Start-Hidden $true; exit } # the restart button of the page; anew, as an update may have replaced this file
  # 75 comes from mAIndory/__init__.py; the page is still open and works again after the restart
  if ($p.ExitCode -ne 75) { break }
  Write-Host 'mAIndory has crashed, mostly because the memory of the graphics card was not enough. It is restarting now ...' -ForegroundColor Yellow
}
if ($p.ExitCode) {
  # Otherwise the window would close together with the error message
  Write-Host 'mAIndory ended unexpectedly, see the messages above.' -ForegroundColor Red
  Show-Reason
  Read-Host 'Press Enter to close'
}
