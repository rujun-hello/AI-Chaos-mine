function Start-OllamaService {
    $scriptRoot = $PSScriptRoot | Split-Path -Parent  # PersonalityEngine/
    $configPath = Join-Path $scriptRoot "config\settings.json"
    $config = Get-Content $configPath -Raw | ConvertFrom-Json

    Write-Host "&#128640; 正在启动 Ollama 服务..." -ForegroundColor Blue

    # &#128721; 终止端口冲突进程
    Stop-ConflictingProcesses -Port 11434

    # &#127760; 设置环境变量
    $env:OLLAMA_HOST = "0.0.0.0:11434"
    $env:OLLAMA_ORIGINS = "*"

    # &#9881;️ 启动服务
    Start-Process -FilePath "ollama" -ArgumentList "serve" -NoNewWindow

    # &#9203; 等待服务就绪
    Wait-ForServiceReady -Port 11434 -MaxAttempts 60

    # &#128230; 确保模型存在
    Ensure-ModelExists -ModelName $config.services.ollama.defaultModel

    Write-Host "&#10004; Ollama 服务启动成功" -ForegroundColor Green
}

function Stop-ConflictingProcesses {
    param([int]$Port)
    $conflicts = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($conflicts) {
        Write-Host "发现端口冲突，正在清理..." -ForegroundColor Yellow
        $conflicts | ForEach-Object {
            Stop-Process -Id $_.OwningProcess -Force
        }
    }
}

function Wait-ForServiceReady {
    param([int]$Port, [int]$MaxAttempts = 60)
    $attempt = 0
    while ($attempt -lt $MaxAttempts) {
        try {
            Invoke-RestMethod -Uri "http://localhost:$Port/api/tags" -TimeoutSec 1
            return
        } catch {
            Start-Sleep -Seconds 1
            $attempt++
        }
    }
    throw "服务启动超时"
}

function Ensure-ModelExists {
    param([string]$ModelName)
    $models = ollama list
    if (-not $models -match $ModelName) {
        Write-Host "正在拉取模型: $ModelName" -ForegroundColor Cyan
        ollama pull $ModelName
    }
}
