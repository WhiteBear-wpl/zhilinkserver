param(
    [string]$ComposeFile = "docker-compose.yml",
    [string]$RegistryHost = "crpi-eefcning5bny4gcx.cn-shanghai.personal.cr.aliyuncs.com",
    [string]$RegistryNamespace = "workorder0",
    [string]$GitHubRegistry = "",
    [switch]$ForcePull
)

function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    Write-Host "[$Level] $Message"
}

function Get-ComposeImages {
    param([string]$ComposeFilePath)
    $yaml = Get-Content $ComposeFilePath -Raw
    $images = @()
    $lines = $yaml -split "\r?\n"
    $currentService = $null
    foreach ($line in $lines) {
        $trimmed = $line.TrimStart()
        if ($trimmed -match '^(\w[\w-]*):$' -and $line[0] -ne ' ') {
            $currentService = $matches[1]
            continue
        }
        if ($currentService -and $trimmed -match '^image:\s*(\S+)') {
            $images += [pscustomobject]@{
                Service = $currentService
                Image = $matches[1]
                Type = 'remote'
            }
            $currentService = $null
        }
        if ($currentService -and $trimmed -match '^build:') {
            $images += [pscustomobject]@{
                Service = $currentService
                Image = $null
                Type = 'build'
            }
            $currentService = $null
        }
    }
    return $images
}

function Test-DockerImageExists {
    param([string]$ImageName)
    $exists = docker image inspect $ImageName 2>$null
    return $LASTEXITCODE -eq 0
}

function Tag-ImageIfMissing {
    param([string]$SourceImage, [string]$TargetImage)
    if (-not (Test-DockerImageExists $TargetImage)) {
        Write-Log "Tagging image $SourceImage as $TargetImage"
        docker tag $SourceImage $TargetImage
        if ($LASTEXITCODE -ne 0) {
            Write-Log "Failed to tag $SourceImage to $TargetImage" "ERROR"
            return $false
        }
    }
    return $true
}

function Pull-RemoteImage {
    param([string]$ImageName)
    $aliImage = "$RegistryHost/$RegistryNamespace/$ImageName"
    $ghImage = if ($GitHubRegistry) { "$GitHubRegistry/$ImageName" } else { $null }

    Write-Log "Checking local image: $ImageName"
    if ((-not $ForcePull) -and (Test-DockerImageExists $ImageName)) {
        Write-Log "Already have local image: $ImageName"
        return $true
    }

    Write-Log "Trying pull from Aliyun: $aliImage"
    docker pull $aliImage
    if ($LASTEXITCODE -eq 0) {
        Write-Log "Pulled $aliImage"
        if (-not (Tag-ImageIfMissing $aliImage $ImageName)) {
            return $false
        }
        return $true
    }

    if ($ghImage) {
        Write-Log "Aliyun pull failed, trying GitHub registry: $ghImage" "WARN"
        docker pull $ghImage
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Pulled $ghImage"
            if (-not (Tag-ImageIfMissing $ghImage $ImageName)) {
                return $false
            }
            return $true
        }
    }

    Write-Log "Aliyun/GitHub pull failed, trying Docker Hub for $ImageName" "WARN"
    docker pull $ImageName
    if ($LASTEXITCODE -ne 0) {
        Write-Log "Docker Hub pull failed for $ImageName" "ERROR"
        return $false
    }

    Write-Log "Pulled $ImageName from Docker Hub"
    return $true
}

function Build-LocalImage {
    param([string]$Service, [string]$ComposeFilePath)
    Write-Log "Building local image for service $Service"
    docker compose build $Service
    if ($LASTEXITCODE -ne 0) {
        Write-Log "Build failed for service $Service" "ERROR"
        return $false
    }
    return $true
}

function Verify-Image {
    param([string]$ImageName)
    if (-not (Test-DockerImageExists $ImageName)) {
        Write-Log "Verify failed: image $ImageName does not exist" "ERROR"
        return $false
    }
    Write-Log "Verified image $ImageName exists"
    return $true
}

# Resolve compose path relative to current working directory
$composePath = Resolve-Path $ComposeFile
$images = Get-ComposeImages $composePath

if (-not $images) {
    Write-Log "No images found in compose file." "ERROR"
    exit 1
}

$remoteImages = $images | Where-Object { $_.Type -eq 'remote' }
$buildServices = $images | Where-Object { $_.Type -eq 'build' }

foreach ($item in $remoteImages) {
    $imageName = $item.Image
    if (-not $imageName) { continue }

    if (Test-DockerImageExists $imageName -and -not $ForcePull) {
        Write-Log "Remote image already exists: $imageName"
        continue
    }

    if (-not (Pull-RemoteImage $imageName)) {
        Write-Log "Failed to pull remote image $imageName" "ERROR"
        exit 1
    }
    Verify-Image $imageName | Out-Null
}

foreach ($item in $buildServices) {
    $service = $item.Service

    if (-not (Build-LocalImage $service $composePath)) {
        exit 1
    }
}

Write-Log "All required images are ready."
Write-Log "You can now run: docker compose up -d"