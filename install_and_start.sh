#!/bin/bash

echo "========================================"
echo "   Docker 安装检查和 Milvus 启动"
echo "========================================"
echo ""

echo "[1/4] 检查 Docker 安装状态..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装"
    echo ""
    echo "请先安装 Docker："
    echo "Mac: https://www.docker.com/products/docker-desktop"
    echo "Linux: curl -fsSL https://get.docker.com | sh"
    echo ""
    exit 1
fi

echo "✓ Docker 已安装"
docker --version
echo ""

echo "[2/4] 检查 Docker 运行状态..."
if ! docker ps &> /dev/null; then
    echo "⚠️  Docker 未运行"
    echo ""
    echo "请启动 Docker："
    echo "Mac: 打开 Docker Desktop 应用"
    echo "Linux: sudo systemctl start docker"
    echo ""
    exit 1
fi

echo "✓ Docker 正在运行"
echo ""

echo "[3/4] 启动 Milvus 向量数据库..."
echo "正在拉取 Milvus 镜像（首次运行需要几分钟）..."
docker-compose up -d

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Milvus 启动失败"
    exit 1
fi

echo ""
echo "✓ Milvus 已启动"
echo ""

echo "[4/4] 检查 Milvus 状态..."
sleep 5
docker ps

echo ""
echo "========================================"
echo "   ✓ 配置完成！"
echo "========================================"
echo ""
echo "Milvus 已成功启动！"
echo ""
echo "下一步："
echo "1. 打开新的终端窗口"
echo "2. 运行命令：cd backend"
echo "3. 运行命令：python main.py"
echo "4. 访问：http://localhost:8000"
echo ""
