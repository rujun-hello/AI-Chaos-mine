# Personality Engine - AI助手项目说明

以下是为您准备的项目README文件，包含了所有必要的信息和美观的格式：

```markdown
# Personality Engine
<p align="center">
  <img src="https://cdn-icons-png.flaticon.com/512/1198/1198358.png" alt="Logo" width="80" height="80">
  <h3 align="center">深度推理AI助手</h3>
  <p align="center">一款基于Ollama的现代化AI聊天应用，专注于深度推理和复杂问题解答</p>
</p>

## &#128204; 项目概述
Personality Engine是一款功能强大的AI助手应用，结合了现代化的Web界面与强大的本地AI模型能力。系统提供实时聊天、服务器状态监控、情绪感知等功能，为用户提供智能化的对话体验。

## &#128295; 核心特性
- &#10004; 现代化聊天界面，支持完整的对话历史记录
- &#10004; 实时服务器状态监控与健康检查
- &#10004; 智能情绪指示系统，动态显示AI当前状态
- &#10004; 响应式设计，完美适配各种设备
- &#10004; RESTful API接口，便于集成和扩展
- &#10004; 一键部署脚本，简化安装过程

## &#128161; 技术栈
| 类别 | 技术 |
|------|------|
| 前端 | HTML5, CSS3, JavaScript |
| 后端 | Python Flask |
| AI引擎 | Ollama + DeepSeek-R1模型 |
| 部署 | PowerShell脚本 |

## &#128293; 快速开始

### 前提条件
- Windows 10+ 系统
- Python 3.8+
- Ollama已安装

### 安装步骤
1. 克隆项目仓库
```bash
git clone https://github.com/yourusername/PersonalityEngine.git
cd PersonalityEngine
```

2. 运行部署脚本
```powershell
.\deploy.ps1
```

3. 访问应用
- Web界面: http://localhost:5000
- Ollama API: http://localhost:11434

## &#128279; API接口

### 发送消息
```http
POST /api/chat
Content-Type: application/json

{
  "message": "你是谁？",
  "system_message": "你是深度推理助手"
}
```

### 健康检查
```http
GET /health
```

## &#128201; 界面预览
!界面截图
*(实际使用时请替换为真实截图)*

## &#9888; 重要提示
- 此版本为开发环境配置，生产环境建议：
  - 使用Gunicorn替代Flask开发服务器
  - 配置Nginx反向代理
  - 启用HTTPS加密
  - 定期备份数据

## &#128161; 贡献指南
欢迎提交Pull Request改进项目。请确保：
- 代码符合PEP8规范
- 添加适当的注释
- 包含单元测试
- 更新文档

## &#127919; 联系方式
如有问题或建议，请联系：your.email@example.com

## &#128274; 许可证
本项目采用MIT许可证 - 详情见LICENSE文件
```

## 使用说明

1. 将此内容保存为项目中的 `README.md` 文件
2. 根据您的实际需求修改以下部分：
   - 头像图片链接
   - GitHub仓库地址
   - 联系邮箱
   - 界面截图（可先删除占位符）
   - 必要时调整技术栈和部署说明

3. 上传到GitHub后，该页面将成为项目的主页，向访问者清晰展示项目信息。

这个README文件包含了完整的项目介绍、安装指南、API文档和使用说明，能够帮助其他开发者快速了解和使用您的项目。