function Start-OllamaService {
    param([string]$ModelName = "deepseek-r1:7b")
    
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
    Ensure-ModelExists -ModelName $ModelName
    
    Write-Host "&#10004; Ollama 服务启动成功" -ForegroundColor Green
}

function Start-ApiService {
    $projectPath = $PSCommandPath | Split-Path -Parent | Split-Path -Parent
    $venvPath = Join-Path $projectPath "venv"
    $appPath = Join-Path $projectPath "src\app.py"
    
    if (-not (Test-Path $venvPath)) {
        throw "&#10060; 虚拟环境不存在: $venvPath"
    }
    
    if (-not (Test-Path $appPath)) {
        throw "&#10060; Flask应用入口不存在: $appPath"
    }
    
    # &#128013; 激活虚拟环境
    & "$venvPath\Scripts\Activate.ps1"
    
    # &#128187; 启动Flask应用
    Start-Process -FilePath "python" -ArgumentList "src\app.py" -NoNewWindow
    
    Write-Host "&#128640; API 服务已启动" -ForegroundColor Blue
}

function Monitor-AllServices {
    param([string[]]$ExpectedServices)
    while ($true) {
        $allHealthy = $true
        foreach ($service in $ExpectedServices) {
            if ($service -eq "Ollama") {
                $status = Test-OllamaHealth
            } elseif ($service -eq "API") {
                $status = Test-ApiHealth
            }
            
            if (-not $status) {
                Write-Host "&#9888; $service 服务异常!" -ForegroundColor Red
                $allHealthy = $false
            }
        }
        
        if ($allHealthy) {
            Write-Host "&#10004; 所有服务运行正常" -ForegroundColor Green
            break
        }
        Start-Sleep -Seconds 5
    }
}

function Test-OllamaHealth {
    try {
        Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 3
        return $true
    } catch {
        return $false
    }
}

function Test-ApiHealth {
    try {
        Invoke-RestMethod -Uri "http://localhost:5000/health" -TimeoutSec 3
        return $true
    } catch {
        return $false
    }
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

function Wait-ForExit {
    while ($true) {
        $key = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
        if ($key.Character -eq 'q') {
            Write-Host "正在关闭服务..." -ForegroundColor Yellow
            Stop-Process -Name "python" -Force
            Stop-Process -Name "ollama" -Force
            exit
        }
    }
}
