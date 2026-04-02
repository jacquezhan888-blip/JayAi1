@echo off
chcp 65001 > nul
echo ========================================
echo    Docker 安装检查和 Milvus 启动
echo ========================================
echo.

echo [1/4] 检查 Docker 安装状态...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker 未安装
    echo.
    echo 请先安装 Docker Desktop：
    echo 1. 访问：https://www.docker.com/products/docker-desktop
    echo 2. 下载 Windows 版本
    echo 3. 运行安装程序
    echo 4. 重启电脑
    echo.
    echo 安装完成后，重新运行此脚本
    pause
    exit /b 1
)

echo ✓ Docker 已安装
docker --version
echo.

echo [2/4] 检查 Docker 运行状态...
docker ps >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Docker 未运行
    echo.
    echo 请启动 Docker Desktop：
    echo 1. 在开始菜单找到 "Docker Desktop"
    echo 2. 点击启动
    echo 3. 等待托盘图标显示绿色（约30秒）
    echo.
    pause
)

echo ✓ Docker 正在运行
echo.

echo [3/4] 启动 Milvus 向量数据库...
echo 正在拉取 Milvus 镜像（首次运行需要几分钟）...
docker-compose up -d

if errorlevel 1 (
    echo.
    echo ❌ Milvus 启动失败
    pause
    exit /b 1
)

echo.
echo ✓ Milvus 已启动
echo.

echo [4/4] 检查 Milvus 状态...
timeout /t 5 /nobreak > nul
docker ps

echo.
echo ========================================
echo    ✓ 配置完成！
echo ========================================
echo.
echo Milvus 已成功启动！
echo.
echo 下一步：
echo 1. 打开新的命令行窗口
echo 2. 运行命令：cd backend
echo 3. 运行命令：python main.py
echo 4. 访问：http://localhost:8000
echo.
echo 按任意键退出...
pause > nul
