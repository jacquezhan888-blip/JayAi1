# 快速启动指南（智谱AI版本）

## 5分钟快速配置

### 步骤 1：获取智谱AI API密钥（2分钟）

1. 访问 https://open.bigmodel.cn/
2. 注册/登录账号
3. 进入 API密钥页面：https://open.bigmodel.cn/usercenter/apikeys
4. 点击"生成API密钥"
5. 复制你的密钥（格式：`xxxxxxxx.xxxxxxxxx`）

### 步骤 2：运行配置脚本（1分钟）

```bash
python setup_zhipuai.py
```

粘贴你的API密钥，脚本会自动配置所有设置。

### 步骤 3：启动Milvus（1分钟）

```bash
docker-compose up -d
```

如果还没安装Docker，先安装 Docker Desktop。

### 步骤 4：启动服务（1分钟）

```bash
cd backend
python main.py
```

### 步骤 5：开始使用

打开浏览器访问：http://localhost:8000

## 常见问题

### Q: Docker怎么安装？
A: 访问 https://www.docker.com/products/docker-desktop/ 下载安装

### Q: 不想用Docker怎么办？
A: 可以安装Milvus Standalone版本，或暂时使用Demo模式预览界面

### Q: API密钥格式不对？
A: 智谱AI密钥格式包含点号，例如：`1234567890.abcdefg`

### Q: 免费额度多少？
A: 查看官网活动，新用户通常有免费试用额度

## 验证配置

启动服务后，访问 http://localhost:8000/docs

在API文档中测试 `/api/chat/ask` 接口。

## 费用参考

- **glm-4-flash**: ¥0.1/百万tokens（约70万字）
- **glm-4**: ¥1/百万tokens
- **glm-3-turbo**: ¥0.05/百万tokens

日常使用推荐 **glm-4-flash**，性价比高。

## 下一步

- 查看 [docs/ZHIPUAI_SETUP.md](docs/ZHIPUAI_SETUP.md) 了解详细配置
- 查看 [README.md](README.md) 了解完整功能
- 上传文档开始使用

## 技术支持

- 智谱AI文档：https://open.bigmodel.cn/dev/api
- 问题反馈：GitHub Issues
