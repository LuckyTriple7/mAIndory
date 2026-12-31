# Reads and writes mAIndory.ini; used by start.ps1 and the installer.
function Get-Entry([string]$ini, [string]$name) {
  if (-not (Test-Path -LiteralPath $ini)) { return }
  $line = Get-Content -LiteralPath $ini -Encoding UTF8 | Where-Object { $_ -match "^\s*$name\s*=\s*\S" } | Select-Object -Last 1
  if ($line) { ($line -split '=', 2)[1].Trim().Trim('"') }
}

function Get-Setting([string]$ini, [string]$name) {
  $entry = Get-Entry $ini $name
  if (-not $entry) { return }
  $path = [Environment]::ExpandEnvironmentVariables($entry).TrimEnd('\')
  if ($path -notmatch '^([A-Za-z]:\\.|\\\\[^\\]+\\[^\\]+)') { throw "mAIndory.ini: $name needs a complete folder, for example D:\mAIndory\$name (not $path)" }
  $path
}

# The file always exists and always shows the folders in use; own changes and comments stay
function Set-Setting([string]$ini, [hashtable]$values) {
  $lines = @(if ((Test-Path -LiteralPath $ini) -and (Get-Item -LiteralPath $ini).Length) { Get-Content -LiteralPath $ini -Encoding UTF8 } else {
    '; Folders of mAIndory. Change them in mAIndory with the gear at the top right or here: change the path after the =, save, restart mAIndory.'
    ''
    '; The finished pictures go here.'
    'Bilder='
    ''
    '; The models are here. Subfolders: background_removal, checkpoints, diffusion_models,'
    '; loras, text_encoders, upscale_models, vae and vae_approx. So LoRAs belong in ...\loras.'
    'Modelle='
  })
  foreach ($name in 'Bilder', 'Modelle') {
    if (-not $values[$name]) { continue }
    $entry = "$name=$($values[$name].TrimEnd('\'))"
    $at = @(0..($lines.Count - 1) | Where-Object { $lines[$_] -match "^\s*$name\s*=" })
    if ($at.Count) { $lines[$at[-1]] = $entry } else { $lines += $entry }
  }
  if (-not ($lines -match '^\s*SkySend\s*=')) {
    $lines += '', '; Optional: address of your own SkySend server, to share pictures encrypted with a link,', '; for example https://share.example.com. Empty means off.', 'SkySend='
  }
  if (-not ($lines -match '^\s*Branch\s*=')) {
    $lines += '', '; Where new versions of mAIndory come from: main (stable) or dev (the latest, less tested).', "Branch=$(if ($values.Branch) { $values.Branch } else { 'main' })"
  }
  if (-not ($lines -match '^\s*Verschlüsselung\s*=')) {
    $lines += '', '; Save new pictures encrypted: an (on) or aus (off). Please change it with the gear in mAIndory,', '; where you also find the key for a backup.', 'Verschlüsselung=aus'
  }
  [IO.File]::WriteAllLines($ini, [string[]]$lines, (New-Object Text.UTF8Encoding $true)) # with BOM, so every editor shows the umlauts
}
