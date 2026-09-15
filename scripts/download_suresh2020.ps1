param(
    [string]$RecordPath = "audits/zenodo_record_4147456.json",
    [string]$Destination = "data/raw/suresh2020",
    [string]$ManifestPath = "audits/data_manifest.csv"
)

$ErrorActionPreference = "Stop"
$repoRoot = [System.IO.Path]::GetFullPath((Get-Location).Path)
$recordFile = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $RecordPath))
$destinationRoot = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $Destination))

if (-not $destinationRoot.StartsWith($repoRoot + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Destination must remain inside the repository: $destinationRoot"
}
if (-not (Test-Path -LiteralPath $recordFile -PathType Leaf)) {
    throw "Zenodo record is missing: $recordFile"
}

New-Item -ItemType Directory -Force -Path $destinationRoot | Out-Null
$record = Get-Content -Raw -LiteralPath $recordFile | ConvertFrom-Json
$expectedBytes = ($record.files | Measure-Object -Property size -Sum).Sum
$manifestRows = @()

Write-Output "Record: $($record.id) DOI $($record.metadata.doi)"
Write-Output "Files: $($record.files.Count); expected bytes: $expectedBytes"
Write-Output "Destination: $destinationRoot"

foreach ($entry in ($record.files | Sort-Object key)) {
    $target = Join-Path $destinationRoot $entry.key
    $partial = "$target.part"
    $expectedMd5 = ($entry.checksum -replace '^md5:', '').ToLowerInvariant()

    if (Test-Path -LiteralPath $target -PathType Leaf) {
        $actualSize = (Get-Item -LiteralPath $target).Length
        $actualMd5 = (Get-FileHash -Algorithm MD5 -LiteralPath $target).Hash.ToLowerInvariant()
        if ($actualSize -eq $entry.size -and $actualMd5 -eq $expectedMd5) {
            Write-Output "VERIFIED existing $($entry.key)"
            $manifestRows += [pscustomobject]@{
                file = $entry.key
                source_url = $entry.links.self
                expected_bytes = [int64]$entry.size
                actual_bytes = [int64]$actualSize
                expected_md5 = $expectedMd5
                actual_md5 = $actualMd5
                verified_utc = [DateTime]::UtcNow.ToString("o")
                zenodo_record = [string]$record.id
                dataset_doi = [string]$record.metadata.doi
            }
            continue
        }
        throw "Existing target failed integrity checks and was preserved: $target"
    }

    if (Test-Path -LiteralPath $partial -PathType Leaf) {
        $partialSize = (Get-Item -LiteralPath $partial).Length
        if ($partialSize -gt $entry.size) {
            throw "Partial file exceeds expected size and was preserved: $partial"
        }
        Write-Output "RESUME $($entry.key) from $partialSize bytes"
    } else {
        Write-Output "DOWNLOAD $($entry.key) ($($entry.size) bytes)"
    }

    $url = $entry.links.self
    & curl.exe -L --fail --retry 8 --retry-delay 3 --retry-all-errors --continue-at - $url -o $partial
    if ($LASTEXITCODE -ne 0) {
        throw "curl failed for $($entry.key) with exit code $LASTEXITCODE"
    }

    $downloadedSize = (Get-Item -LiteralPath $partial).Length
    if ($downloadedSize -ne $entry.size) {
        throw "Size mismatch for $($entry.key): $downloadedSize != $($entry.size)"
    }
    $downloadedMd5 = (Get-FileHash -Algorithm MD5 -LiteralPath $partial).Hash.ToLowerInvariant()
    if ($downloadedMd5 -ne $expectedMd5) {
        throw "MD5 mismatch for $($entry.key): $downloadedMd5 != $expectedMd5"
    }

    Move-Item -LiteralPath $partial -Destination $target
    Write-Output "VERIFIED new $($entry.key)"
    $manifestRows += [pscustomobject]@{
        file = $entry.key
        source_url = $entry.links.self
        expected_bytes = [int64]$entry.size
        actual_bytes = [int64]$downloadedSize
        expected_md5 = $expectedMd5
        actual_md5 = $downloadedMd5
        verified_utc = [DateTime]::UtcNow.ToString("o")
        zenodo_record = [string]$record.id
        dataset_doi = [string]$record.metadata.doi
    }
}

$manifestFile = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $ManifestPath))
$manifestParent = Split-Path -Parent $manifestFile
New-Item -ItemType Directory -Force -Path $manifestParent | Out-Null
$manifestRows | Export-Csv -LiteralPath $manifestFile -NoTypeInformation -Encoding utf8
Write-Output "Manifest: $manifestFile"
Write-Output "All files verified."
