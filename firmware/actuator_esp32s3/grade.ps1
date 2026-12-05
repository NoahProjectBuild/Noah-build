param(
    [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

if ($Target -eq "pio") {
    Write-Host "=== Running PlatformIO ESP32-S3 Build ===" -ForegroundColor Cyan
    python -m platformio run -d $Root
    exit $LASTEXITCODE
}

$vcvars = @(
    "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat",
    "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat",
    "C:\Program Files\Microsoft Visual Studio\2022\Professional\VC\Auxiliary\Build\vcvars64.bat"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $vcvars) {
    Write-Error "Visual Studio BuildTools vcvars64.bat not found."
    exit 2
}

$cmd = "`"$vcvars`" > nul && cd /d `"$Root`" && cl /nologo /std:c++17 /EHsc /W4 /WX /D_CRT_SECURE_NO_WARNINGS /Iinclude tests_host\test_core_suite.cpp /Fe:tests_host\test_core_suite.exe && tests_host\test_core_suite.exe $Target"
cmd /c $cmd
exit $LASTEXITCODE
