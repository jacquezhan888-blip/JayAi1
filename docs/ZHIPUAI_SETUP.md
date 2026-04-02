# 智谱AI API 配置指南

## 快速开始

### 1. 获取API密钥

1. 访问智谱AI开放平台：https://open.bigmodel.cn/
2. 注册/登录账号
3. 进入「API密钥」页面：https://open.bigmodel.cn/usercenter/apikeys
4. 点击「生成API密钥」
5. 复制你的API密钥（格式类似：`xxxxxxxx.xxxxxxxxx`）

### 2. 配置系统

编辑 `backend/.env` 文件：

```bash
# 将 your_zhipuai_api_key_here 替换为你的真实API密钥
ZHIPUAI_API_KEY=xxxxxxxx.xxxxxxxxx
```

### 3. 安装依赖

```bash
pip install zhipuai
```

或安装所有依赖：

```bash
pip install -r backend/requirements.txt
```

### 4. 重启服务

```bash
cd backend
python main.py
```

## 智谱AI模型选择

系统默认使用 `glm-4-flash` 模型，这是智谱AI的高性价比模型。

### 可用模型

- **glm-4-flash**（推荐）：快速响应，适合日常问答
- **glm-4**：更强大的能力，适合复杂任务
- **glm-3-turbo**：经济实惠，适合简单任务

### 修改模型

如需更换模型，编辑 `backend/services/llm_service.py`：

```python
def _call_zhipuai(self, prompt: str, context_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
    response = self.zhipuai_client.chat.completions.create(
        model="glm-4",  # 修改这里
        messages=[...],
        max_tokens=2048
    )
```

## 价格参考

（截至2024年3月，具体价格请以官网为准）

- **glm-4-flash**: ¥0.1/百万tokens（输入）
- **glm-4**: ¥1/百万tokens（输入）
- **glm-3-turbo**: ¥0.05/百万tokens（输入）

## 优势

✅ **国内访问稳定**：无需翻墙，速度快
✅ **中文理解优秀**：专为中文优化
✅ **价格实惠**：比国外API便宜很多
✅ **简单易用**：API类似OpenAI格式
✅ **免费额度**：新用户有免费试用额度

## 常见问题

### Q: API密钥格式是什么样的？
A: 格式类似 `id.secret`，例如：`1234567890.abcdefghijklmnopqrst`

### Q: 如何查看余额和使用量？
A: 登录 https://open.bigmodel.cn/usercenter/balance

### Q: 免费额度有多少？
A: 新用户通常有一定免费额度，具体查看官网活动

### Q: 调用失败怎么办？
A: 检查：
- API密钥是否正确
- 账户余额是否充足
- 网络连接是否正常

## 测试API

配置完成后，可以测试：

```bash
# Python测试脚本
from zhipuai import ZhipuAI

client = ZhipuAI(api_key="你的API密钥")
response = client.chat.completions.create(
    model="glm-4-flash",
    messages=[{"role": "user", "content": "你好"}]
)
print(response.choices[0].message.content)
```

## 技术支持

- 官方文档：https://open.bigmodel.cn/dev/api
- 问题反馈：https://open.bigmodel.cn/dev/help
