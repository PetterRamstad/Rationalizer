# Builds main.pdf with the local MiKTeX install (pdfLaTeX -> Biber -> pdfLaTeX x2), about 20 seconds.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File <this folder>\build.ps1
# 'Continue': MiKTeX writes an update reminder to stderr, which 'Stop' would treat as fatal.
$ErrorActionPreference = 'Continue'
Set-Location $PSScriptRoot
$bin = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64"
& "$bin\pdflatex.exe" -interaction=nonstopmode main.tex | Out-Null
& "$bin\biber.exe" main | Out-Null
& "$bin\pdflatex.exe" -interaction=nonstopmode main.tex | Out-Null
& "$bin\pdflatex.exe" -interaction=nonstopmode main.tex | Out-Null
$errors = Select-String -Path main.log -Pattern '^! ' | ForEach-Object { $_.Line }
if ($errors) { Write-Host "LaTeX errors:"; $errors; exit 1 }
Write-Host ((Select-String -Path main.log -Pattern 'Output written on .*').Matches.Value)
