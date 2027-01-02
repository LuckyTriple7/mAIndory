# The icon next to the clock; helfer.py starts it and does the work. Exit code 0 ends the helper too.
param([int]$Port, [int]$Owner)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
Add-Type -Namespace KI -Name Win -MemberDefinition @"
[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindowEx(IntPtr parent, IntPtr after, string cls, string title);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr window, int command);
[DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr window);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
"@
function Get-TextWindow { [KI.Win]::FindWindowEx([IntPtr]::Zero, [IntPtr]::Zero, 'ConsoleWindowClass', 'mAIndory program (keep open)') } # the title from start.ps1
$target = Split-Path $PSScriptRoot
$link = Join-Path ([Environment]::GetFolderPath('Startup')) 'mAIndory Helfer.lnk'
$script:misses = 0; $script:code = 1

function Show-State($found) {
  $icon.Text = $found.text.Substring(0, [Math]::Min(63, $found.text.Length)) # Windows allows no more
  $open.Enabled = $found.state -in 'off', 'running', 'locked'
  $start.Enabled = $found.state -in 'off', 'failed'
  $stop.Enabled = $found.state -ne 'off'
}
function Send-Action([string]$name) {
  try { Show-State (Invoke-RestMethod "http://127.0.0.1:$Port/$name" -Method Post -TimeoutSec 30) }
  catch { [void][Windows.Forms.MessageBox]::Show("Das hat nicht geklappt: $($_.Exception.Message)", 'mAIndory Helfer') }
}
function Set-Autostart([bool]$on) {
  try { if ($on) { Copy-Item -LiteralPath "$target\mAIndory Helfer.lnk" $link } else { Remove-Item -LiteralPath $link } }
  catch { [void][Windows.Forms.MessageBox]::Show("Das hat nicht geklappt: $($_.Exception.Message)", 'mAIndory Helfer') }
}
# The same as the desktop icon: starts mAIndory if needed and opens its window
$openPage = { if ($open.Enabled) { Start-Process powershell.exe "-NoProfile -ExecutionPolicy Bypass -File `"$target\start.ps1`"" -WorkingDirectory $target -WindowStyle Hidden } }

$menu = New-Object Windows.Forms.ContextMenuStrip
$open = $menu.Items.Add('mAIndory öffnen'); $open.add_Click($openPage)
$open.Font = New-Object Drawing.Font $open.Font, ([Drawing.FontStyle]::Bold) # what a double click does
$start = $menu.Items.Add('Ohne Fenster starten'); $start.add_Click({ Send-Action 'start' })
$text = $menu.Items.Add('Textfenster anzeigen')
$text.add_Click({
  $window = Get-TextWindow
  if ([KI.Win]::IsWindowVisible($window)) { [void][KI.Win]::ShowWindow($window, 0) }
  else { [void][KI.Win]::ShowWindow($window, 1); [void][KI.Win]::SetForegroundWindow($window) }
})
$stop = $menu.Items.Add('mAIndory beenden')
$stop.add_Click({ if ([Windows.Forms.MessageBox]::Show('mAIndory beenden? Ein Bild, das gerade entsteht, geht verloren.', 'mAIndory Helfer', 'OKCancel', 'Warning') -eq 'OK') { Send-Action 'stop' } })
[void]$menu.Items.Add('-')
$auto = $menu.Items.Add('Helfer mit Windows starten'); $auto.add_Click({ Set-Autostart (-not (Test-Path -LiteralPath $link)) })
$quit = $menu.Items.Add('Helfer beenden'); $quit.add_Click({ $script:code = 0; [Windows.Forms.Application]::Exit() })
$menu.add_Opening({
  $auto.Checked = Test-Path -LiteralPath $link
  $window = Get-TextWindow; $text.Enabled = $window -ne [IntPtr]::Zero; $text.Checked = [KI.Win]::IsWindowVisible($window)
})

$icon = New-Object Windows.Forms.NotifyIcon
$icon.Icon = New-Object Drawing.Icon "$target\mAIndory.ico", ([Windows.Forms.SystemInformation]::SmallIconSize)
$icon.Text = 'mAIndory Helfer'
$icon.ContextMenuStrip = $menu
$icon.add_DoubleClick($openPage)
$icon.Visible = $true

$timer = New-Object Windows.Forms.Timer
$timer.Interval = 3000
$timer.add_Tick({
  if (-not (Get-Process -Id $Owner -ErrorAction SilentlyContinue)) { [Windows.Forms.Application]::Exit(); return } # it ended, the next one brings its own icon
  try { Show-State (Invoke-RestMethod "http://127.0.0.1:$Port/status" -TimeoutSec 2); $script:misses = 0 }
  catch { if (++$script:misses -ge 5) { [Windows.Forms.Application]::Exit() } } # the helper is gone
})
$timer.Start()
[Windows.Forms.Application]::Run()
$icon.Dispose()
exit $script:code
