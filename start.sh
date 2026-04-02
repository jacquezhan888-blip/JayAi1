#!/bin/bash

echo "========================================"
echo "   AI知识库问答系统 - 快速启动"
echo "========================================"
echo ""

echo "[1/3] 检查 Milvus 状态..."
if ! docker ps | grep -q milvus; then
    echo "⚠️  Milvus 未运行，正在启动..."
    docker-compose up -d
    sleep 10
else
    echo "✓ Milvus 已运行"
fi

echo ""
echo "[2/3] 检查 Python 虚拟环境..."
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

echo "激活虚拟环境..."
source venv/bin/activate

echo ""
echo "[3/3] 安装/更新依赖..."
pip install -q -r backend/requirements.txt

echo ""
echo "========================================"
echo "   启动 FastAPI 服务..."
echo "========================================"
echo ""
echo "服务地址:"
echo "  - 主页: http://localhost:8000/index.html"
echo "  - API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

cd backend
python main.py
