# tests/utils/api_client.py
import requests
import logging
import time

class APIClient:
    def __init__(self, base_url, token=None):
        self.base_url = base_url
        self.headers = {}
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
    
    def set_token(self, token):
        """动态更新 Token"""
        self.headers["Authorization"] = f"Bearer {token}"

    def post(self, endpoint, json=None, files=None, **kwargs):
        """封装 POST 请求"""
        url = f"{self.base_url}{endpoint}"
        
        # ⏱️ 1. 开始计时
        start_time = time.time()
        
        try:
            # 2. 发送请求
            response = requests.post(url, headers=self.headers, json=json, files=files, **kwargs)
            
            # ⏱️ 3. 结束计时
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            # 🔧 [关键修复] 手动把耗时挂载到 response 对象上
            response.latency_ms = duration_ms
            
            logging.info(f"POST {url} | Status: {response.status_code} | Time: {duration_ms:.2f}ms")
            if response.status_code != 200:
                print(f"\n[Error] 后端返回异常: {response.status_code}")
                print(f"[Error] 响应内容: {response.text}")

            return response
        except Exception as e:
            logging.error(f"请求失败: {e}")
            raise e

    def get(self, endpoint, **kwargs):
        """封装 GET 请求"""
        url = f"{self.base_url}{endpoint}"
        start_time = time.time()
        
        response = requests.get(url, headers=self.headers, **kwargs)
        
        end_time = time.time()
        response.latency_ms = (end_time - start_time) * 1000
        
        logging.info(f"GET {url} | Status: {response.status_code}")
        return response
