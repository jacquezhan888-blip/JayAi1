# Docker Desktop 安装指南（Windows）

## 为什么需要Docker？

Milvus向量数据库需要Docker容器运行。Docker Desktop是Windows上最流行的Docker管理工具。

## 安装步骤

### 1. 系统要求检查

确认你的系统满足要求：
- Windows 10 64位：专业版、企业版或教育版（版本21H2或更高）
- Windows 11 64位：家庭版或专业版
- 启用Hyper-V和容器功能
- 至少4GB内存

### 2. 下载Docker Desktop

访问官网下载：https://www.docker.com/products/docker-desktop/

或直接下载链接：
- Windows 64位：https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe

### 3. 安装Docker Desktop

1. 运行下载的安装程序
2. 确保勾选以下选项：
   - ✅ Use WSL 2 instead of Hyper-V（推荐）
   - ✅ Add shortcut to desktop
3. 点击"Ok"开始安装
4. 安装完成后重启电脑

### 4. 首次启动配置

重启后：
1. 启动Docker Desktop
2. 接受服务协议
3. 根据提示选择使用教程（可以跳过）
4. 等待Docker引擎启动（状态栏显示绿色）

### 5. 验证安装

打开新的命令提示符或PowerShell，运行：

```bash
docker --version
docker run hello-world
```

如果显示版本信息并成功运行hello-world容器，说明安装成功！

## 安装后的配置

### 更新镜像源（可选，加速下载）

在Docker Desktop设置中：
1. 点击右上角齿轮图标
2. 选择"Docker Engine"
3. 添加以下配置：

```json
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com"
  ]
}
```

4. 点击"Apply & Restart"

## 常见问题

### Q: 安装失败提示需要WSL 2？
A: Docker Desktop需要WSL 2支持。安装会提示你下载，或手动下载：
https://aka.ms/wsl2kernel

### Q: 启动时提示BIOS错误？
A: 需要在BIOS中启用虚拟化技术（VT-x或AMD-V）

### Q: Windows 10家庭版可以用吗？
A: 可以！使用WSL 2后家庭版也能运行Docker Desktop

### Q: 安装后Docker无法启动？
A:
1. 确认Hyper-V已启用（控制面板→程序→启用或关闭Windows功能）
2. 检查BIOS虚拟化是否开启
3. 以管理员身份运行Docker Desktop

## 快速测试

安装完成后，在命令行运行：

```bash
docker --version
docker ps
```

应该能看到Docker版本信息。

## 下一步

安装Docker Desktop后，返回这里，我将帮你：
1. 启动Milvus向量数据库
2. 启动完整的AI知识库系统
3. 测试文档上传和问答功能

## 预计时间

- Docker Desktop下载：约10分钟（取决于网络）
- 安装过程：约5分钟
- 重启电脑：必须
- 总计：约20-30分钟
