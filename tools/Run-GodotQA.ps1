# Keep test saves, settings and shader cache in a writable, ignored folder.
# Example: .\tools\Run-GodotQA.ps1 --headless res://tools/audio_exit.tscn
# Example: .\tools\Run-GodotQA.ps1 --windowed --resolution 1280x720 res://tools/lumen_atlas.tscn ++ check 7 11 20
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$godot = Join-Path $PSScriptRoot 'godot\Godot_v4.4.1-stable_win64_console.exe'
$profileDir = Join-Path $project '.godot\qa_userdata'
$log = Join-Path $profileDir 'last-run.log'
New-Item -ItemType Directory -Force -Path $profileDir | Out-Null
# PowerShell consumes an unquoted -- before calling a script.
$engineArgs = foreach ($argument in $args) {
    if ($argument -eq '++') { '--' } else { $argument }
}
$original = $env:APPDATA
$originalLocal = $env:LOCALAPPDATA
try {
    $env:APPDATA = $profileDir
    $env:LOCALAPPDATA = $profileDir
    & $godot --path $project --audio-driver Dummy --log-file $log @engineArgs
    $result = $LASTEXITCODE
} finally {
    $env:APPDATA = $original
    $env:LOCALAPPDATA = $originalLocal
}
if ($result -ne 0) { throw "Godot exited with code $result. See $log" }
if (Select-String -LiteralPath $log -Pattern 'ERROR:|WARNING: ObjectDB|Resource still in use:|Leaked instance:' -Quiet) {
    throw "Godot reported errors or unreleased resources. See $log"
}

