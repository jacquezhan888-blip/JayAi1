# 配置完成报告

## 已完成配置

### 1. API密钥配置
- **API密钥**: 66fc8e469a8940ac8774c5ff074f6479.ojOgKNsAZj0pQeiO
- **API地址**: https://open.bigmodel.cn/api/anthropic
- **状态**: 已配置并测试成功

### 2. 配置文件已更新
- `.env` - API密钥已保存
- `config.py` - 已设置使用Anthropic提供器
- `llm_service.py` - 已支持自定义base_url

### 3. API测试结果
```
[SUCCESS] API连接成功！
使用tokens: 38
```

## 下一步启动

### 方案A：完整功能（需要Milvus）

1. **启动Milvus向量数据库**
   ```bash
   docker-compose up -d
   ```

2. **停止Demo服务器**
   - 在运行Demo的终端按 Ctrl+C

3. **启动完整服务**
   ```bash
   cd backend
   python main.py
   ```

4. **访问系统**
   - 打开浏览器: http://localhost:8000
   - 上传文档 -> 开始问答

### 方案B：快速体验（无需Milvus）

如果暂时不想安装Milvus，可以先体验界面：

Demo服务器已在运行：http://localhost:8000

注意：Demo模式只显示模拟数据，不能进行真实的文档处理和问答。

### 方案C：轻量级部署（无Milvus）

如果你只想测试基本的LLM问答功能（不使用向量检索），可以修改配置：

```python
# 在 backend/config.py 中
# 暂时禁用Milvus依赖
MILVUS_ENABLED = False
```

## 测试完整功能

当Milvus启动后，你可以：

1. **上传文档**
   - 访问 http://localhost:8000/upload.html
   - 上传PDF/Word/TXT文件

2. **智能问答**
   - 访问 http://localhost:8000/chat.html
   - 基于上传的文档进行问答

3. **管理文档**
   - 访问 http://localhost:8000/index.html
   - 查看/删除文档

## 常用命令

```bash
# 查看Milvus状态
docker ps | grep milvus

# 启动Milvus
docker-compose up -d

# 停止Milvus
docker-compose down

# 测试API（已完成）
python backend/test_api.py

# 启动服务
cd backend
python main.py
```

## API费用说明

智谱AI的Claude兼容接口：
- 按实际使用量计费
- 新用户通常有免费额度
- 查看余额: https://open.bigmodel.cn/usercenter/balance

## 故障排查

如果遇到问题：

1. **API调用失败**
   - 检查网络连接
   - 确认API密钥有效
   - 查看账户余额

2. **Milvus连接失败**
   - 确认Docker已安装
   - 检查Milvus容器状态: `docker ps`
   - 重启Milvus: `docker-compose restart`

3. **端口被占用**
   - 修改 `backend/config.py` 中的 `API_PORT`
   - 或停止占用8000端口的程序

## 技术支持

- 智谱AI文档: https://open.bigmodel.cn/dev/api
- 项目文档: README.md
- 配置详解: docs/ZHIPUAI_SETUP.md
