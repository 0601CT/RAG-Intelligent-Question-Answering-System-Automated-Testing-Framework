import requests
import time
import logging

class APIClient:
    def __init__(self, base_url, token=None):
        self.base_url = base_url
        self.headers = {"Authorization": f"Bearer {token}"} if token else {}

    def set_token(self, token):
        self.headers["Authorization"] = f"Bearer {token}"

    def post(self, endpoint, json=None, files=None, **kwargs):
        url = f"{self.base_url}{endpoint}"
        
        # ⏱️ 埋点：开始计时
        start_time = time.perf_counter()
        
        try:
            response = requests.post(url, headers=self.headers, json=json, files=files, **kwargs)
            
            # ⏱️ 埋点：结束计时
            end_time = time.perf_counter()
            duration_ms = (end_time - start_time) * 1000
            
            # 将耗时挂载到 response 对象上，方便后续断言使用
            response.latency_ms = duration_ms
            
            logging.info(f"POST {url} | Status: {response.status_code} | Time: {duration_ms:.2f}ms")
            return response
        except Exception as e:
            logging.error(f"Request Failed: {e}")
            raise e
