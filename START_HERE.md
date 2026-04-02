# 完整功能启动指南

## 🎯 你的目标
安装Docker → 启动Milvus → 运行完整版AI知识库系统

---

## 📋 步骤清单

### ✅ 第1步：安装Docker Desktop（如果还未安装）

#### 下载地址
https://www.docker.com/products/docker-desktop

#### 安装要点
1. 运行下载的安装程序
2. **重要**：勾选 "Use WSL 2 instead of Hyper-V"
3. 点击 "Ok" 开始安装
4. 安装完成后**重启电脑**

#### 验证安装
打开新的命令提示符或PowerShell，运行：
```bash
docker --version
```

如果显示版本信息（如 `Docker version 24.x.x`），说明安装成功！

---

### ✅ 第2步：启动Docker Desktop

#### Windows
1. 在开始菜单找到 "Docker Desktop"
2. 点击启动
3. 等待系统托盘的Docker图标变为**绿色**（约30秒）
4. 当图标变绿后，Docker已就绪

#### 验证运行
```bash
docker ps
```

如果显示容器列表（即使为空），说明Docker正在运行。

---

### ✅ 第3步：启动Milvus向量数据库

**重要**：在项目根目录（E:\AICOCO）运行启动脚本

#### Windows用户
```bash
install_and_start.bat
```

#### Mac/Linux用户
```bash
chmod +x install_and_start.sh
./install_and_start.sh
```

#### 脚本会做什么？
1. 检查Docker是否安装和运行
2. 拉取Milvus Docker镜像（首次约5-10分钟）
3. 启动Milvus服务
4. 显示运行状态

#### 手动启动（如果脚本失败）
```bash
docker-compose up -d
```

---

### ✅ 第4步：验证Milvus运行

```bash
# 检查容器状态
docker ps | grep milvus
```

应该看到至少3个容器在运行：
- milvus-standalone
- milvus-etcd
- milvus-minio

---

### ✅ 第5步：启动完整版服务

**停止Demo服务器**（如果在运行）：
在Demo服务器的终端按 `Ctrl+C`

**启动完整版服务器**：
```bash
cd backend
python main.py
```

应该看到类似输出：
```
==================================================
🚀 AI知识库问答系统启动中...
==================================================

1. 初始化数据库...
✓ 数据库初始化成功
2. 连接Milvus向量数据库...
✓ 已连接到Milvus: localhost:19530
✓ 集合 'knowledge_base' 创建成功
3. 加载Embedding模型...
✓ 模型加载成功

✓ 系统启动完成！
```

---

### ✅ 第6步：开始使用

打开浏览器访问：**http://localhost:8000**

1. **上传文档**：http://localhost:8000/upload.html
   - 上传PDF、Word或TXT文件
   - 系统自动处理和向量化

2. **智能问答**：http://localhost:8000/chat.html
   - 基于上传的文档提问
   - AI会检索相关内容并回答

3. **管理知识库**：http://localhost:8000/index.html
   - 查看所有文档
   - 删除不需要的文档

---

## 🔧 常见问题

### Q1: Docker Desktop安装后无法启动？
**A**:
1. 确认BIOS虚拟化已启用
2. 以管理员身份运行Docker Desktop
3. 检查Windows功能中Hyper-V是否启用

### Q2: docker-compose命令不存在？
**A**:
- Docker Desktop自带docker-compose
- 确认Docker Desktop正在运行
- 尝试重启命令提示符

### Q3: Milvus启动失败？
**A**:
```bash
# 查看详细日志
docker-compose logs milvus

# 重启Milvus
docker-compose restart

# 完全重建
docker-compose down
docker-compose up -d
```

### Q4: 端口冲突？
**A**:
如果19530端口被占用，编辑 `docker-compose.yml` 修改端口映射。

### Q5: 如何停止Milvus？
```bash
docker-compose down
```

---

## 📊 系统状态检查

运行以下命令检查所有组件：

```bash
# Docker状态
docker --version
docker ps

# Milvus状态
docker ps | grep milvus

# API服务
curl http://localhost:8000/health
```

---

## 💾 存储和清理

### Milvus数据位置
- Windows: `./docker/volumes/milvus`
- 数据持久化在本地，不会因为容器停止而丢失

### 清理所有数据
```bash
# 停止并删除容器
docker-compose down -v

# 删除数据目录
rm -rf docker/volumes
```

---

## 🎉 完成后的功能

启动成功后，你将拥有：
- ✅ 完整的文档上传和处理
- ✅ 高性能向量检索
- ✅ 智能问答（基于文档内容）
- ✅ 多轮对话支持
- ✅ 知识库管理

---

## 📞 需要帮助？

如果遇到问题：
1. 查看本文档的"常见问题"部分
2. 检查Docker和Milvus日志
3. 确认防火墙没有阻止端口
4. 查看 `CONFIG_COMPLETE.md` 了解配置详情

---

## ⏱️ 预计时间

| 步骤 | 时间 |
|------|------|
| 安装Docker | 15-20分钟 |
| 启动Docker | 1分钟 |
| 启动Milvus（首次）| 5-10分钟 |
| 启动服务 | 1分钟 |
| **总计** | **25-35分钟** |

Milvus镜像只需要下载一次，之后启动只需几秒。
