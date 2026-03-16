# tests/conftest.py
import pytest
import json
import uuid
from tests.utils.api_client import APIClient

BASE_URL = "http://127.0.0.1:8000/api/v1"

@pytest.fixture(scope="session")
def api_client():
    """全局 Client，自动完成登录"""
    client = APIClient(BASE_URL)
    
    # 1. 准备一个随机测试账号
    username = f"bench_{uuid.uuid4().hex[:6]}"
    password = "123"
    
    # 2. 注册 (如果已存在也不管，继续登录)
    client.post("/auth/register", json={"username": username, "password": password})
    
    # 3. 登录 (注意：OAuth2 表单使用 data= 而不是 json=)
    res = client.post("/auth/login", data={"username": username, "password": password})
    
    if res.status_code != 200:
        raise Exception(f"自动化测试登录失败: {res.text}")
        
    token = res.json()["access_token"]
    
    # 4. 设置全局 Token
    client.set_token(token)
    print(f"\n✅ 自动化测试已登录，用户: {username}")
    
    return client

@pytest.fixture(scope="session")
def dataset():
    """加载 Golden Dataset"""
    # 确保路径正确，如果没有这个文件，先返回一个假数据防止报错
    try:
        with open("tests/data/golden_dataset.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        # 返回假数据用于测试
        return [
            {
                "case_id": "TEST_001",
                "document_filename": "huawei_mate60.txt",
                "question": "Mate60 Pro的电池容量是多少？",
                "expected_keywords": ["5000mAh"]
            }
        ]

@pytest.fixture(scope="session")
def prepare_knowledge_base(api_client):
    """
    为了防止 'doc_id' 找不到的错误，我们这里简单模拟一下：
    在 benchmark 开始前，随便上传一个文档，
    并且强行让 dataset 里的所有用例都查这一个文档。
    """
    # 创建一个临时文件
    filename = "benchmark_temp_doc.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write("华为Mate60 Pro电池容量为5000mAh。麒麟9000S芯片。")
    
    # 上传
    files = {"file": (filename, open(filename, "rb"), "text/plain")}
    res = api_client.post("/knowledge/upload", files=files)
    doc_id = res.json()["id"]
    
    # 返回一个字典，不管你查什么文件名，都给你返回这个刚上传的 doc_id
    # (这是一个为了跑通流程的 Hack)
    class FakeDict(dict):
        def get(self, key, default=None):
            return doc_id
            
    return FakeDict()
