#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智谱AI快速配置脚本
"""
import os
from pathlib import Path

def setup_zhipuai():
    """配置智谱AI"""
    print("\n" + "="*50)
    print("   智谱AI API 配置向导")
    print("="*50 + "\n")

    print("📖 使用说明：")
    print("1. 访问 https://open.bigmodel.cn/usercenter/apikeys")
    print("2. 生成或复制你的API密钥")
    print("3. 粘贴到下面\n")

    api_key = input("请输入你的智谱AI API密钥: ").strip()

    if not api_key:
        print("❌ 未输入API密钥，配置取消")
        return False

    # 验证格式
    if '.' not in api_key:
        print("⚠️  警告：API密钥格式可能不正确（通常包含点号）")
        confirm = input("是否继续？(y/n): ").strip().lower()
        if confirm != 'y':
            return False

    # 更新.env文件
    env_file = Path(__file__).parent / "backend" / ".env"

    if env_file.exists():
        content = env_file.read_text(encoding='utf-8')
        # 替换或添加ZHIPUAI_API_KEY
        if "ZHIPUAI_API_KEY=" in content:
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith("ZHIPUAI_API_KEY="):
                    lines[i] = f"ZHIPUAI_API_KEY={api_key}"
            content = '\n'.join(lines)
        else:
            content += f"\nZHIPUAI_API_KEY={api_key}\n"
    else:
        # 创建新的.env文件
        content = f"""# LLM API Keys
ZHIPUAI_API_KEY={api_key}

# 其他API（可选）
# ANTHROPIC_API_KEY=your_anthropic_api_key
# OPENAI_API_KEY=your_openai_api_key
"""

    env_file.write_text(content, encoding='utf-8')

    print("\n✅ 配置完成！")
    print(f"   API密钥已保存到: {env_file}")

    # 安装依赖
    print("\n📦 安装智谱AI依赖包...")
    os.system("pip install zhipuai -q")

    print("\n" + "="*50)
    print("   配置完成！")
    print("="*50)
    print("\n下一步：")
    print("1. 启动Milvus（如果还未启动）：")
    print("   docker-compose up -d")
    print("\n2. 启动服务：")
    print("   cd backend")
    print("   python main.py")
    print("\n3. 访问：")
    print("   http://localhost:8000")
    print("="*50 + "\n")

    return True

if __name__ == "__main__":
    try:
        setup_zhipuai()
    except KeyboardInterrupt:
        print("\n\n❌ 配置已取消")
    except Exception as e:
        print(f"\n❌ 配置失败: {str(e)}")
