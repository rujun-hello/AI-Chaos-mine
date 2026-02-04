function Start-ApiService {
    $scriptRoot = $PSScriptRoot | Split-Path -Parent  # PersonalityEngine/
    $venvPath = Join-Path $scriptRoot "venv"
    $appPath = Join-Path $scriptRoot "src\app.py"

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
