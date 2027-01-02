<#
.SYNOPSIS
  Installs mAIndory: ComfyUI, the image models, the page and a desktop icon.
.DESCRIPTION
  Can be started again at any time: what is there stays, interrupted downloads continue, the page is updated.
.PARAMETER Target
  Installation folder, e.g. D:\mAIndory. An existing portable ComfyUI in it is used.
.PARAMETER Modelle
  Your own folder for the image models, e.g. D:\AI\Models. It is kept in mAIndory.ini.
.PARAMETER Bilder
  Your own folder for the finished pictures. It is kept in mAIndory.ini.
.PARAMETER KreaInt8
  Also installs Krea 2 Turbo INT8, the more precise version of Krea 2 (12.6 GB).
.PARAMETER ZImage
  Also installs Z-Image-Turbo (10 GB).
.PARAMETER Chroma
  Also installs Chroma1-HD (14 GB).
.PARAMETER SDXL
  Also installs SDXL 1.0 (6.5 GB).
.PARAMETER Extras
  Also installs SeedVR2 (sharpen photos), SAM 3.1 (find things), SDPose (copy poses) and a detector for AI pictures, 8.2 GB together.
.PARAMETER Chat
  Also installs Gemma 4 E4B for the chat and "Describe picture" (7.5 GB).
.PARAMETER Video
  Also installs Wan 2.2 5B for short videos from pictures or text (18.1 GB).
.PARAMETER Yes
  Asks no questions.
.PARAMETER Update
  Only replaces mAIndory itself and asks nothing. The page uses it.
.PARAMETER NoShortcut
  Creates no desktop icon.
#>
[CmdletBinding()]
param([string]$Target, [string]$Modelle, [string]$Bilder, [switch]$KreaInt8, [switch]$ZImage, [switch]$Chroma, [switch]$SDXL, [switch]$Extras, [switch]$Chat, [switch]$Video, [switch]$Yes, [switch]$Update, [switch]$NoShortcut)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue' # the progress bar of Expand-Archive slows it down
$version = '0.123.0.0'
if ($Update) { $Yes = $true }
. "$PSScriptRoot\app\einstellungen.ps1"

# Fixed revisions with checksums, so everyone gets the tested files
$comfy = @{ Name = 'ComfyUI 0.50.0'; Size = 1970315900; Hash = 'ee186ed7678eba4ce4afde6c1d4c0ff8eff708043fa7bf926c2bdb28e7b59f1d'
  Url = 'https://github.com/Comfy-Org/ComfyUI/releases/download/v0.50.0/ComfyUI_windows_portable_nvidia.7z' }
$comfyAmd = @{ Name = 'ComfyUI 0.50.0 for AMD'; Size = 1587621825; Hash = 'e225d57f159956f0625d7118ce92f6a370e01d71751b7440c55cb3ed8baf7563'
  Url = 'https://github.com/Comfy-Org/ComfyUI/releases/download/v0.50.0/ComfyUI_windows_portable_amd.7z' }
$hf = 'https://huggingface.co'
$krea = "$hf/Comfy-Org/Krea-2/resolve/588feaf955b08b9ac4723eeb751752ab045dba71"
$zimg = "$hf/Comfy-Org/z_image_turbo/resolve/6fc90a3b1b653e935a0d175e260736de25b84df5/split_files"
$chromaHd = "$hf/Comfy-Org/Chroma1-HD/resolve/595f6c4194ea076c87f2d88f753f331edc221644/split_files"
$seed = "$hf/Comfy-Org/SeedVR2/resolve/a31b4bb015e3c4c5e0f518cfbe071c808e3929ce"
$pose = "$hf/Comfy-Org/SDPose/resolve/acb43fbe8142b54d9ebd52b720b81dd4e14c8d81"
$wan = "$hf/Comfy-Org/Wan-2.2/resolve/5df3a4a3ed0628002308022198249dbbbd045d09/split_files"
$detect = "$hf/haywoodsloan/ai-image-detector-deploy/resolve/4ae1822603cb1ec980c217cfde1ef1b8e0477a16"
$models = @(
  @{ Set = 'Krea'; Path = 'diffusion_models\krea2_turbo_nvfp4.safetensors'; Size = 7673668448; Url = "$krea/diffusion_models/krea2_turbo_nvfp4.safetensors"; Hash = '61527003b2d537055494d01bc8efe51d6e86e64192ba23e3721a5647231fe394' }
  @{ Set = 'Krea'; Path = 'text_encoders\qwen3vl_4b_fp8_scaled.safetensors'; Size = 5242467968; Url = "$krea/text_encoders/qwen3vl_4b_fp8_scaled.safetensors"; Hash = '54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094' }
  @{ Set = 'Krea'; Path = 'vae\qwen_image_vae.safetensors'; Size = 253806246; Url = "$krea/vae/qwen_image_vae.safetensors"; Hash = 'a70580f0213e67967ee9c95f05bb400e8fb08307e017a924bf3441223e023d1f' }
  @{ Set = 'Krea'; Path = 'loras\krea2_identity_edit_v2_r128.safetensors'; Size = 914188768; Url = "$hf/conradlocke/krea2-identity-edit/resolve/f33b26291c640e8ec50b0da420bfee3c9a660daa/krea2_identity_edit_v2_r128.safetensors"; Hash = '2082515f1eb66532f5efb5343eb15048a29e3abe9f356e35e784cc60d00b45f7' }
  @{ Set = 'Krea'; Path = 'loras\krea2_general_edit_v2_r128.safetensors'; Size = 914188760; Url = "$hf/conradlocke/krea2-identity-edit/resolve/f33b26291c640e8ec50b0da420bfee3c9a660daa/krea2_general_edit_v2_r128.safetensors"; Hash = 'fbca6ab74b9bef3db8de1d4a49b93d4fe7a778f5d4ae6995e0769ea8de736f00' }
  @{ Set = 'Krea'; Path = 'loras\krea2_anypaint_rank32.safetensors'; Size = 228587752; Url = "$hf/yijunwang2/krea2-anypaint/resolve/83e2d68707d838677037f0ec8fa79a5684386e06/krea2_anypaint_rank32.safetensors"; Hash = '3a7d09f6b27f8ead160d340f2f59c11f4ee635c4a1ee87ffd8b1b9f9ba412f7a' }
  @{ Set = 'Krea'; Path = 'upscale_models\RealESRGAN_x4plus.safetensors'; Size = 66857836; Url = "$hf/Comfy-Org/Real-ESRGAN_repackaged/resolve/5fd49b7b278836f48af63ecd314d0f98ab336105/RealESRGAN_x4plus.safetensors"; Hash = '37f9a931c215f040aa6d50f711f2cb115f713c46df1d0d6469a8bd7bfe9a60bb' }
  @{ Set = 'Krea'; Path = 'background_removal\birefnet.safetensors'; Size = 444473596; Url = "$hf/Comfy-Org/BiRefNet/resolve/884af709e9b795d89dafbf97f29c8d6a2386f5c6/background_removal/birefnet.safetensors"; Hash = '9ab37426bf4de0567af6b5d21b16151357149139362e6e8992021b8ce356a154' }
  @{ Set = 'Extras'; Path = 'diffusion_models\seedvr2_3b_int8_convrot.safetensors'; Size = 3458259704; Url = "$seed/diffusion_models/seedvr2_3b_int8_convrot.safetensors"; Hash = 'c3dec8bcc5916843a8a858572970597462e1f2dc598d6dfd818f6cd40f53a157' }
  @{ Set = 'Extras'; Path = 'vae\seedvr2_ema_vae_fp16.safetensors'; Size = 501324814; Url = "$seed/vae/seedvr2_ema_vae_fp16.safetensors"; Hash = '20678548f420d98d26f11442d3528f8b8c94e57ee046ef93dbb7633da8612ca1' }
  @{ Set = 'Extras'; Path = 'checkpoints\sam3.1_multiplex_fp16.safetensors'; Size = 1745546848; Url = "$hf/Comfy-Org/sam3.1/resolve/7bb8374780a725b4353ed31f3a9395c9742b5621/checkpoints/sam3.1_multiplex_fp16.safetensors"; Hash = '9ba99c92703c2e8b4f47de2d34a539bb8e18923049e238b780d70dbe6368eb03' }
  @{ Set = 'Extras'; Path = 'checkpoints\sdpose_wholebody_fp16.safetensors'; Size = 1916645792; Url = "$pose/checkpoints/sdpose_wholebody_fp16.safetensors"; Hash = '63d01f9a7494560693b24767f4469d59c9d3266b31ff0a253e74d1e611442721' }
  @{ Set = 'Extras'; Path = 'diffusion_models\rt_detr_v4-x-hgnet_fp16.safetensors'; Size = 123968978; Url = "$pose/diffusion_models/rt_detr_v4-x-hgnet_fp16.safetensors"; Hash = '581f9af9bbabb664d1891cbccd823308b176ecd409146f954dfa39af3bec2476' }
  @{ Set = 'Extras'; Path = 'loras\krea2_turbo_openpose_controlnet.safetensors'; Size = 228587504; Url = "$hf/thedeoxen/Krea-2-pose-controlnet/resolve/1da9762ca46e6c9e4014b309bf0147889f10982a/krea2_turbo_openpose_controlnet.safetensors"; Hash = '0ddc3aafce4abdf7af3309b2f00c1bacdf15df1f2b4fb7adc9ff71795da90ecf' }
  @{ Set = 'Extras'; Path = 'ai_detection\config.json'; Size = 1162; Url = "$detect/config.json"; Hash = 'c589bc2ce35f5cda9e978939a3d6e77a0c1f5d83bcd69cf6006e74e8b84b971f' }
  @{ Set = 'Extras'; Path = 'ai_detection\preprocessor_config.json'; Size = 363; Url = "$detect/preprocessor_config.json"; Hash = 'e6454a33e41423972799327db81ca10509ac30daf664123591a1dbd8ddf9e470' }
  @{ Set = 'Extras'; Path = 'ai_detection\model.safetensors'; Size = 780886280; Url = "$detect/model.safetensors"; Hash = '3a4439d47a41dc62ef1b4ca5067f2954da0652e8c3ced36705820adc6c1abe31' }
  @{ Set = 'KreaInt8'; Path = 'diffusion_models\krea2_turbo_int8_convrot.safetensors'; Size = 13492686496; Url = "$krea/diffusion_models/krea2_turbo_int8_convrot.safetensors"; Hash = '8e4eeda70dd5037ab1ba2bef6b417f9f901e26093117cf397f741fc1fdaaf3f1' }
  @{ Set = 'Chat'; Path = 'text_encoders\gemma4_e4b_it_int8_convrot.safetensors'; Size = 8090965702; Url = "$hf/Comfy-Org/gemma-4/resolve/63d0f7c476756b88910170c1df75e2384ea1af31/text_encoders/gemma4_e4b_it_int8_convrot.safetensors"; Hash = '974d0c838ef4ac1a989b06ccb4e57691c21b6270dd8e345ffa7531f9388f117c' }
  @{ Set = 'Video'; Path = 'diffusion_models\wan2.2_ti2v_5B_fp16.safetensors'; Size = 9999658848; Url = "$wan/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors"; Hash = '456f901338bd9eadbded3828b819109a9b68e8a525ca5cf8d0049a69fcfeca1e' }
  @{ Set = 'Video'; Path = 'text_encoders\umt5_xxl_fp8_e4m3fn_scaled.safetensors'; Size = 6735906897; Url = "$wan/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors"; Hash = 'c3355d30191f1f066b26d93fba017ae9809dce6c627dda5f6a66eaa651204f68' }
  @{ Set = 'Video'; Path = 'vae\wan2.2_vae.safetensors'; Size = 1409400960; Url = "$wan/vae/wan2.2_vae.safetensors"; Hash = 'e40321bd36b9709991dae2530eb4ac303dd168276980d3e9bc4b6e2b75fed156' }
  @{ Set = 'ZImage'; Path = 'diffusion_models\z_image_turbo_nvfp4.safetensors'; Size = 4509509600; Url = "$zimg/diffusion_models/z_image_turbo_nvfp4.safetensors"; Hash = 'a553c889dbcb910de4c98293237573219a37007c1074a3f04576646a088bd5c8' }
  @{ Set = 'ZImage'; Path = 'text_encoders\qwen_3_4b_fp8_mixed.safetensors'; Size = 5631994051; Url = "$zimg/text_encoders/qwen_3_4b_fp8_mixed.safetensors"; Hash = '72450b19758172c5a7273cf7de729d1c17e7f434a104a00167624cba94f68f15' }
  @{ Set = 'ZImage', 'Chroma'; Path = 'vae\z_image_ae.safetensors'; Size = 335304388; Url = "$zimg/vae/ae.safetensors"; Hash = 'afc8e28272cd15db3919bacdb6918ce9c1ed22e96cb12c4d5ed0fba823529e38' }
  @{ Set = 'Chroma'; Path = 'diffusion_models\Chroma1-HD-fp8mixed.safetensors'; Size = 9193379316; Url = "$chromaHd/diffusion_models/Chroma1-HD-fp8mixed.safetensors"; Hash = 'a2928ca6075f308f4d5e2182e2b96120fa8ad270ec6ea9b1b5c724c85c49a575' }
  @{ Set = 'Chroma'; Path = 'text_encoders\t5xxl_fp8_e4m3fn_scaled.safetensors'; Size = 5157348688; Url = "$hf/comfyanonymous/flux_text_encoders/resolve/6af2a98e3f615bdfa612fbd85da93d1ed5f69ef5/t5xxl_fp8_e4m3fn_scaled.safetensors"; Hash = 'a498f0485dc9536735258018417c3fd7758dc3bccc0a645feaa472b34955557a' }
  @{ Set = 'SDXL'; Path = 'checkpoints\sd_xl_base_1.0.safetensors'; Size = 6938078334; Url = "$hf/stabilityai/stable-diffusion-xl-base-1.0/resolve/462165984030d82259a11f4367a4eed129e94a7b/sd_xl_base_1.0.safetensors"; Hash = '31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b' }
)
$preview = @{ Size = 22642902; Hash = '04766eac0221b5390b985ae3fdcca652cbb4b1e8b82b28ea7ff89dfad1b1a93f'
  Url = 'https://raw.githubusercontent.com/madebyollin/taehv/9055eee0391548d1787938d040a161cbe396bf98/safetensors/taew2_1.safetensors' }

function Write-Step([string]$text) { Write-Host "`n$text" -ForegroundColor Cyan }
function Get-Gb([double]$bytes) { ($bytes / 1GB).ToString('N1', [cultureinfo]::InvariantCulture) + ' GB' }
function Test-Answer([string]$question) { (Read-Host "$question (y/n)") -match '^\s*(j|y)' <# j: ja #> }

# Downloads to <file>.part, continues an interrupted download and only accepts the expected content
function Get-File([hashtable]$file, [string]$path) {
  $part = "$path.part"
  [void](New-Item -ItemType Directory -Force (Split-Path $path))
  foreach ($try in 1, 2) {
    $have = if (Test-Path -LiteralPath $part) { (Get-Item -LiteralPath $part).Length } else { 0 }
    if ($have -lt $file.Size) {
      & "$env:SystemRoot\System32\curl.exe" --location --fail --retry 5 --retry-delay 3 --continue-at - --progress-bar --output $part $file.Url
      if ($LASTEXITCODE) { throw "Download interrupted (curl error $LASTEXITCODE): $($file.Url)`nJust start the installer again, it continues from here." }
    }
    Write-Host '  Verifying the checksum ...'
    if ((Get-FileHash -LiteralPath $part -Algorithm SHA256).Hash -eq $file.Hash) { Move-Item -LiteralPath $part $path; return }
    Remove-Item -LiteralPath $part
    Write-Host '  The file was damaged and is downloaded again.' -ForegroundColor Yellow
  }
  throw "The checksum does not match: $($file.Url)"
}

function Expand-7z([string]$archive, [string]$folder) {
  $zip = @("$env:ProgramFiles\7-Zip\7z.exe", "${env:ProgramFiles(x86)}\7-Zip\7z.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($zip) { & $zip x $archive "-o$folder" -y -bso0 } else { & "$env:SystemRoot\System32\tar.exe" -xf $archive -C $folder }
  if ($LASTEXITCODE) { throw "ComfyUI could not be unpacked. Install 7-Zip (winget install 7zip.7zip) and start the installer again." }
}

function New-Link([string]$path, [string]$program, [string]$arguments, [int]$style = 1) {
  $link = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
  $link.TargetPath = $program
  $link.Arguments = $arguments
  $link.WorkingDirectory = $Target
  $link.IconLocation = "$Target\mAIndory.ico,0"
  $link.WindowStyle = $style
  $link.Save()
}

# The AMD card with the most memory, as a Radeon inside the processor is listed too.
# Windows reports at most 4 GB, only the driver's own entry in the registry has the real size
function Get-AmdCard {
  $drivers = Get-ChildItem 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}' -ErrorAction SilentlyContinue | Get-ItemProperty -ErrorAction SilentlyContinue
  Get-CimInstance Win32_VideoController | Where-Object PNPDeviceID -match 'VEN_1002&DEV_\w{4}' | ForEach-Object {
    $id = [regex]::Match($_.PNPDeviceID, 'VEN_1002&DEV_\w{4}').Value
    $memory = $drivers | Where-Object MatchingDeviceId -match $id | ForEach-Object { $_.'HardwareInformation.qwMemorySize' -as [long] } | Sort-Object -Descending | Select-Object -First 1
    [pscustomobject]@{ Name = $_.Name; Memory = $memory; Driver = $_.DriverVersion }
  } | Sort-Object Memory -Descending | Select-Object -First 1
}

function Install-mAIndory {
  Write-Host "mAIndory $version - Installation" -ForegroundColor Green
  if (-not [Environment]::Is64BitOperatingSystem) { throw 'mAIndory needs a 64-bit Windows.' }
  if (-not $Target) {
    $default = 'C:\mAIndory'
    if (-not $Yes) { $Target = (Read-Host "Installation folder (Enter = $default)").Trim().Trim('"') }
    if (-not $Target) { $Target = $default }
  }
  if (-not [IO.Path]::IsPathRooted($Target) -or $Target -notmatch '^[A-Za-z]:\\.') { throw "Please enter a complete folder, for example C:\mAIndory (not `"$Target`")." }
  $Target = [IO.Path]::GetFullPath($Target).TrimEnd('\')
  if ($Target -match 'OneDrive|Nextcloud|Dropbox') { throw 'Please do not use a cloud folder, otherwise the large models are uploaded.' }
  $hasComfy = (Test-Path -LiteralPath "$Target\ComfyUI\main.py") -and (Test-Path -LiteralPath "$Target\python_embeded\python.exe")
  if (-not $hasComfy -and (Test-Path -LiteralPath "$Target\ComfyUI")) { throw "$Target already contains a folder `"ComfyUI`", but no complete portable installation. Please use another folder." }
  if ($Update -and -not $hasComfy) { throw "There is no mAIndory in $Target to update." }
  # Unpacking replaces folders, so only an empty folder or the own interrupted attempt is allowed
  $inside = if (Test-Path -LiteralPath $Target) { @((Get-ChildItem -LiteralPath $Target -Force).Name) } else { @() }
  if (-not $hasComfy -and $inside -and -not ($inside | Where-Object { $_ -in 'ComfyUI.7z', 'ComfyUI.7z.part', 'entpackt', 'mAIndory.ini' })) { throw "The folder $Target is not empty. Please use a new or empty folder." }

  # Paths given now go into mAIndory.ini, otherwise what is already there counts
  $ini = "$Target\mAIndory.ini"
  $chosen = @{ Modelle = $Modelle; Bilder = $Bilder }; $default = @{ Modelle = "$Target\ComfyUI\models"; Bilder = "$Target\Bilder" }
  foreach ($key in @($chosen.Keys)) {
    if (-not $chosen[$key]) { $chosen[$key] = Get-Setting $ini $key }
    elseif ($chosen[$key] -notmatch '^[A-Za-z]:\\.') { throw "Please enter a complete folder for -$key, for example D:\mAIndory\$key." }
    if (-not $chosen[$key]) { $chosen[$key] = $default[$key] }
  }

  Write-Step '1. Checking the computer'
  $gpu = try { & nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader,nounits 2>$null | Select-Object -First 1 } catch { $null }
  $warnings = @()
  if ($gpu) {
    $name, $memory, $driver = $gpu -split ',\s*'
    Write-Host "  $name, $([math]::Round([int]$memory / 1024)) GB, driver $driver"
    if ([int]$memory -lt 7500) { $warnings += 'The graphics card has less than 8 GB of memory. Pictures take very long or fail.' }
    if ([int]($driver -split '\.')[0] -lt 580) { $warnings += 'The NVIDIA driver is too old (580 or newer is needed). Please update it first.' }
  } else {
    $card = Get-AmdCard
    if (-not $card) { throw 'No NVIDIA or AMD graphics card found. mAIndory needs one with at least 8 GB of memory and an up-to-date driver.' }
    Write-Host "  $($card.Name), $(if ($card.Memory) { "$([math]::Round($card.Memory / 1GB)) GB" } else { 'memory unknown' }), driver $($card.Driver)"
    $comfy = $comfyAmd
    $warnings += 'AMD cards are a test. They are meant to work from the Radeon RX 7000 series on; older ones are very slow or fail. Please install the latest AMD driver first.'
    if ($card.Memory -and $card.Memory -lt 15GB) { $warnings += 'The graphics card has less than 16 GB of memory. With AMD pictures can take very long or fail.' }
    if ([Environment]::OSVersion.Version.Build -lt 22000) { $warnings += 'AMD cards need Windows 11.' }
    if ($hasComfy -and -not (Select-String -LiteralPath "$Target\python_embeded\Lib\site-packages\torch\version.py" -Pattern "^hip\b.*= '" -Quiet)) {
      throw "The ComfyUI in $Target is not the one for AMD cards. Please use a new or empty folder, then the right one is downloaded."
    }
  }
  if ((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory -lt 30GB) { $warnings += 'Less than 32 GB of RAM: loading the models can take long or fail.' }
  $warnings | ForEach-Object { Write-Host "  Warning: $_" -ForegroundColor Yellow }

  if (-not $Yes) {
    Write-Host "`nKrea 2 is always installed (pictures from text and from photos). You can add:"
    if (-not $KreaInt8) { $KreaInt8 = Test-Answer '  Krea 2 Turbo INT8, a more precise version of Krea 2, 12.6 GB?' }
    if (-not $ZImage) { $ZImage = Test-Answer '  Z-Image-Turbo, from text only, 10 GB?' }
    if (-not $Chroma) { $Chroma = Test-Answer '  Chroma1-HD, from text only, slower, 14 GB?' }
    if (-not $SDXL) { $SDXL = Test-Answer '  SDXL 1.0, older, many LoRAs, 6.5 GB?' }
    if (-not $Extras) { $Extras = Test-Answer '  Sharpen photos, find things in a picture, copy poses, detect AI pictures, 8.2 GB?' }
    if (-not $Chat) { $Chat = Test-Answer '  Chat and describe pictures with Gemma 4, 7.5 GB?' }
    if (-not $Video) { $Video = Test-Answer '  Short videos from your pictures or from text with Wan 2.2, about 2 to 12 minutes each, 18.1 GB?' }
  }
  $sets = @('Krea') + @(if ($KreaInt8) { 'KreaInt8' }) + @(if ($ZImage) { 'ZImage' }) + @(if ($Chroma) { 'Chroma' }) + @(if ($SDXL) { 'SDXL' }) + @(if ($Extras) { 'Extras' }) + @(if ($Chat) { 'Chat' }) + @(if ($Video) { 'Video' })
  $root = $chosen.Modelle.TrimEnd('\')
  $todo = @($models | Where-Object { (@($_.Set) -match "^($($sets -join '|'))$") -and -not (Test-Path -LiteralPath "$root\$($_.Path)", "$Target\ComfyUI\models\$($_.Path)" | Where-Object { $_ }) })
  if ($Update) { $todo = @() } # a model may have been deleted on purpose
  $download = [double]($todo | ForEach-Object { $_.Size } | Measure-Object -Sum).Sum
  # What each drive needs; the models may lie on another one
  $programDrive = $Target.Substring(0, 2); $modelDrive = Split-Path $root -Qualifier -ErrorAction SilentlyContinue
  $need = @{ $programDrive = 1GB }
  if ($modelDrive) { $need[$modelDrive] += $download }
  # The archive and the unpacked program lie side by side for a moment
  if (-not $hasComfy) { $download += $comfy.Size; $need[$programDrive] += $comfy.Size + 8GB }
  Write-Host "`n  Folder:    $Target`n  Models:    $root`n  Pictures:  $($chosen.Bilder)`n  Download:  $(Get-Gb $download)"
  foreach ($drive in $need.Keys) {
    $free = (New-Object IO.DriveInfo $drive).AvailableFreeSpace
    Write-Host "  Space on ${drive} $(Get-Gb $need[$drive]) needed, $(Get-Gb $free) free"
    if ($free -lt $need[$drive]) { throw "Drive $drive is missing or has too little space." }
  }
  Write-Host "`n  The models have their own licenses, Krea 2 and Identity Edit with restrictions. The links are in the README."
  if (-not $Yes -and -not (Test-Answer 'Accept the licenses and start the installation?')) { Write-Host 'Cancelled, nothing was changed.'; return }
  [void](New-Item -ItemType Directory -Force $Target)
  # The ZIP of GitHub unpacks into mAIndory-<branch>; an entry that is already there stays
  $chosen.Branch = if ($PSScriptRoot -match '\\mAIndory-dev(\\|$)') { 'dev' } else { 'main' }
  Set-Setting $ini $chosen # now, so an interrupted installation remembers the folders

  Write-Step '2. ComfyUI'
  if ($hasComfy) { Write-Host '  Already there, stays unchanged.' } else {
    $archive = "$Target\ComfyUI.7z"; $unpacked = "$Target\entpackt"
    if (-not (Test-Path -LiteralPath $archive)) { Get-File $comfy $archive }
    if (Test-Path -LiteralPath $unpacked) { Remove-Item -LiteralPath $unpacked -Recurse -Force } # left by an interrupted run
    [void](New-Item -ItemType Directory $unpacked)
    Write-Host '  Unpacking, this takes a few minutes ...'
    Expand-7z $archive $unpacked
    # ComfyUI last: only then the installation counts as complete
    Get-ChildItem -LiteralPath "$unpacked\ComfyUI_windows_portable" | Sort-Object { $_.Name -eq 'ComfyUI' } | ForEach-Object {
      if (Test-Path -LiteralPath "$Target\$($_.Name)") { Remove-Item -LiteralPath "$Target\$($_.Name)" -Recurse -Force } # half moved before
      Move-Item -LiteralPath $_.FullName $Target
    }
    Remove-Item -LiteralPath $unpacked, $archive -Recurse -Force
  }

  Write-Step '3. Extensions for Krea 2'
  $nodes = "$Target\ComfyUI\custom_nodes"
  # GitHub may pack an archive anew, so a program file in it is checked. install.py reads this list too
  $extensions = @(
    @{ Folder = 'comfyui-krea2edit-2.0.0'; Url = 'https://github.com/lbouaraba/comfyui-krea2edit/archive/refs/tags/v2.0.0'; Proof = '__init__.py'; Hash = '20c89b7ac7a8c911c05a983b0c1b2b519b7feb7387d2f9d2cb6134ef1731bf77' }
    @{ Folder = 'comfyui-krea2-two-character-composer'; Url = 'https://github.com/cyberdeliaAI/comfyui-krea2-two-character-composer/archive/aeef9f78aaaae69c7ecc30b4af28bbed8cd760f6'; Proof = 'composer.py'; Hash = 'c1d607ab0dfaf6a2d6aa29a099559a883c4a7a03ebb31a776d5a199bf872e65e' }
    @{ Folder = 'krea2-anypaint'; Url = 'https://github.com/alexw5702-afk/krea2-anypaint/archive/4a86729a6127600800165f55399587744adab9e1'; Proof = 'nodes.py'; Hash = '2ff09b17fac23c78312b153b10e7ea4340b6e22ee4f64efa4901c5c59cf7e925' }
    @{ Folder = 'ComfyUI-RBG-SmartSeedVariance'; Url = 'https://github.com/RamonGuthrie/ComfyUI-RBG-SmartSeedVariance/archive/187da1cbfd80a116cc13389ef22b9978ad01783b'; Proof = 'nodes/RBG_Smart_Seed_Variance.py'; Hash = '202ce2679f361b1c260580b03c31155b9bc475de081dd103ca59fa129ee20ea8' }
    @{ Folder = 'comfyui-krea2-efficient-edit'; Url = 'https://github.com/BenDLH/comfyui-krea2-efficient-edit/archive/bdbb1a6bf194a9c300b97fae8206bfe4b3112833'; Proof = 'nodes.py'; Hash = '798f8563801960949ccb197a80ffada1c936e8c5329f2614649a48b251165b79' }
  )
  foreach ($extension in $extensions) {
    if (Test-Path -LiteralPath "$nodes\$($extension.Folder)") { Write-Host "  $($extension.Folder): already there."; continue }
    $temp = Join-Path ([IO.Path]::GetTempPath()) "mAIndory-$([guid]::NewGuid())"
    try {
      [void](New-Item -ItemType Directory $temp)
      Invoke-WebRequest "$($extension.Url).zip" -OutFile "$temp\archiv.zip" -UseBasicParsing
      Expand-Archive "$temp\archiv.zip" "$temp\inhalt"
      $inside = (Get-ChildItem -LiteralPath "$temp\inhalt").FullName
      if ((Get-FileHash -LiteralPath "$inside\$($extension.Proof)").Hash -ne $extension.Hash) { throw "The extension $($extension.Folder) has unexpected content." }
      Copy-Item -LiteralPath $inside "$nodes\$($extension.Folder)" -Recurse
    } finally { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue }
  }

  Write-Step '4. Image models'
  if (-not $todo) { Write-Host '  All already there.' }
  $i = 0
  foreach ($file in $todo) {
    $i++
    Write-Host "  $i of $($todo.Count): $(Split-Path $file.Path -Leaf) ($(Get-Gb $file.Size))"
    Get-File $file "$root\$($file.Path)"
  }
  $small = "$root\vae_approx\lighttaew2_1.safetensors"
  if (-not (Test-Path -LiteralPath $small)) {
    Write-Host '  Preview model'
    $raw = "$Target\vorschau.safetensors"
    Get-File $preview $raw
    [void](New-Item -ItemType Directory -Force (Split-Path $small))
    & "$Target\python_embeded\python.exe" -I "$PSScriptRoot\app\preview-model.py" $raw $small
    if ($LASTEXITCODE) { throw 'The preview model could not be converted.' }
    Remove-Item -LiteralPath $raw
  }

  Write-Step '5. mAIndory'
  $page = "$nodes\mAIndory"
  [void](New-Item -ItemType Directory -Force "$page\web")
  Copy-Item "$PSScriptRoot\app\mAIndory\*.py" $page -Force
  Copy-Item "$PSScriptRoot\app\mAIndory\web\*" "$page\web" -Force
  Copy-Item "$PSScriptRoot\app\start.ps1", "$PSScriptRoot\app\einstellungen.ps1", "$PSScriptRoot\app\mAIndory.ico", "$PSScriptRoot\app\LoRA umwandeln.cmd" $Target -Force
  [void](New-Item -ItemType Directory -Force "$Target\helfer")
  Copy-Item "$PSScriptRoot\app\helfer\*.*" "$Target\helfer" -Force
  New-Link "$Target\mAIndory Helfer.lnk" "$Target\python_embeded\pythonw.exe" "-I `"$Target\helfer\helfer.py`"" # opens no text window
  $desktop = Join-Path ([Environment]::GetFolderPath('Desktop')) 'mAIndory.lnk'
  # An update only renews its own icon: it may have been deleted, or belong to another folder
  if (-not $NoShortcut -and (-not $Update -or (New-Object -ComObject WScript.Shell).CreateShortcut($desktop).Arguments.Contains("`"$Target\start.ps1`""))) {
    New-Link $desktop "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" "-NoProfile -ExecutionPolicy Bypass -File `"$Target\start.ps1`"" 7 # minimized, as it goes on in a hidden window
  }
  Write-Host "`nDone." -ForegroundColor Green
  Write-Host "$(if ($NoShortcut) { "Start: $Target\start.ps1" } else { 'Start it with the icon "mAIndory" on the desktop.' }) The first picture takes longer because the models are loaded."
  Write-Host "The folders for pictures and models are in $ini and can be changed there."
  if ($hasComfy) { Write-Host 'If mAIndory was running, close it and start it again.' }
}

try { Install-mAIndory } catch { Write-Host "`nError: $($_.Exception.Message)" -ForegroundColor Red; exit 1 }
