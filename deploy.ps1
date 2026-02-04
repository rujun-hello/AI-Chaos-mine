$ErrorActionPreference = "Stop"

# ==============================================
# &#128295; 全局变量与初始化
# ==============================================
$scriptRoot = $PSScriptRoot
$projectPath = $scriptRoot

# &#9989; 检查必要的文件是否存在
$requiredFiles = @(
    "services\service_manager.ps1",
    "src\app.py",
    "config\settings.json"
)
foreach ($file in $requiredFiles) {
    if (-not (Test-Path (Join-Path $projectPath $file))) {
        throw "&#10060; 缺少必要文件: $file"
    }
}

# &#128221; 加载配置
$configPath = Join-Path $projectPath "config\settings.json"
$config = Get-Content $configPath -Raw | ConvertFrom-Json

# &#128193; 创建日志目录
$logDir = Join-Path $projectPath "logs"
if (-not (Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir -Force
}
Start-Transcript -Path "$logDir\deploy_$(Get-Date -Format 'yyyyMMddHHmmss').log" -Append

Write-Host "=== PersonalityEngine 全栈部署 ===" -ForegroundColor Green
Write-Host "开始时间: $(Get-Date)" -ForegroundColor Cyan

# ==============================================
# &#128640; 动态导入服务管理器
# ==============================================
$serviceManagerPath = Join-Path $projectPath "services\service_manager.ps1"
. $serviceManagerPath

# ==============================================
# &#127919; 启动核心服务
# ==============================================
Write-Host "&#128640; 正在启动 Ollama 服务..." -ForegroundColor Blue
Start-OllamaService

Write-Host "&#128640; 正在启动 Web API 服务..." -ForegroundColor Blue
Start-ApiService

# ==============================================
# &#128064; 监控服务状态
# ==============================================
Write-Host "&#128269; 正在监控服务状态..." -ForegroundColor Yellow
Monitor-AllServices -ExpectedServices @("Ollama", "API")

# ==============================================
# &#127881; 部署完成提示
# ==============================================
Write-Host "&#10004; 所有服务已就绪!" -ForegroundColor Green
Write-Host "访问地址:" -ForegroundColor Yellow
Write-Host "• Web界面: http://localhost:5000" -ForegroundColor Cyan
Write-Host "• Ollama API: http://localhost:11434" -ForegroundColor Cyan

# ==============================================
# &#9208;️ 保持窗口不关闭
# ==============================================
Wait-ForExit

# ==============================================
# &#128736;️ 辅助函数定义（已在service_manager.ps1中实现）
# ==============================================
