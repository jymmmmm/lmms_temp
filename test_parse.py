import requests
import json

# 代理服务器地址
proxy_url = "http://127.0.0.1:8888/v1/chat/completions"  # 添加正确的API路径
# 你的 OpenAI API 密钥
api_key = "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"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

data = {
    "model": "gpt-4o",
    "messages": [{"role": "user", "content": "Hello world"}],
    "max_tokens": 50
}

# 如果您知道环境中的代理设置，可以明确指定
proxies = None  # 设为None可以尝试绕过环境中的代理设置

try:
    response = requests.post(
        proxy_url, 
        headers=headers, 
        json=data,
        timeout=30,
        proxies=proxies
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {response.headers}")
    print(f"Response Body: {response.text}")
    
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")