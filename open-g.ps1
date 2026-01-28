<#
.SYNOPSIS
    Opens the Google Drive Web URL corresponding to a local file or folder.

.DESCRIPTION
    This script takes a local file path, resolves its Google Drive Web URL using a Python script
    that analyzes the Google Drive for Desktop local database, and then opens that URL
    in the default web browser.

.PARAMETER Path
    The local path to the file or folder in Google Drive.

.EXAMPLE
    .\Open-GDriveWeb.ps1 "G:\My Drive\Documents\Report.docx"
#>

param (
    [Parameter(Mandatory=$true, ValueFromPipeline=$true)]
    [string]$Path
)

# Set path to the Python script
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$PythonScript = Join-Path $ScriptDir "resolve_gdrive_url.py"

# Check if Python script exists
if (-not (Test-Path $PythonScript)) {
    Write-Error "Error: resolve_gdrive_url.py not found in $ScriptDir"
    exit 1
}

# Resolve absolute path
$AbsPath = Convert-Path $Path

Write-Host "Resolving URL for: $AbsPath" -ForegroundColor Cyan

# Call Python script to get URL
try {
    # Using python directly assuming it's in PATH, or use 'py' launcher
    $Url = python $PythonScript "$AbsPath" 2>&1
    
    if ($LASTEXITCODE -eq 0 -and $Url -match "^https://") {
        Write-Host "Success! URL found:" -ForegroundColor Green
        Write-Host $Url -ForegroundColor Yellow
        
        # Open URL in default browser
        Start-Process $Url
    }
    else {
        Write-Error "Failed to resolve URL."
        Write-Error "Output: $Url"
        exit 1
    }
}
catch {
    Write-Error "An error occurred while executing the Python script."
    Write-Error $_
    exit 1
}
