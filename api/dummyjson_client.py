"""dummyjson.com API 测试客户端：封装常用接口调用。

dummyjson 是公开的模拟电商 API 服务，无需 API Key，覆盖用户/商品/认证等场景。
接口文档：https://dummyjson.com/docs
"""
import requests
from utils.logger import get_logger


class DummyJsonClient:
    def __init__(self, base_url: str = "https://dummyjson.com"):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        self.log = get_logger("DummyJsonClient")

    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        self.log.info(f"{method} {url}")
        resp = self.session.request(method, url, timeout=15, **kwargs)
        self.log.info(
            f"响应: {resp.status_code} (耗时 {resp.elapsed.total_seconds()*1000:.0f}ms)"
        )
        return resp

    # ---------- 用户相关 ----------
    def list_users(self, limit: int = 5, skip: int = 0) -> requests.Response:
        """GET /users —— 分页查询用户列表。"""
        return self._request(
            "GET", "/users", params={"limit": limit, "skip": skip}
        )

    def get_user(self, user_id: int) -> requests.Response:
        """GET /users/{id} —— 查询单个用户。"""
        return self._request("GET", f"/users/{user_id}")

    def create_user(self, payload: dict) -> requests.Response:
        """POST /users/add —— 创建用户。"""
        return self._request("POST", "/users/add", json=payload)

    def update_user(self, user_id: int, payload: dict) -> requests.Response:
        """PUT /users/{id} —— 更新用户（部分字段）。"""
        return self._request("PUT", f"/users/{user_id}", json=payload)

    def delete_user(self, user_id: int) -> requests.Response:
        """DELETE /users/{id} —— 删除用户（模拟删除，返回被删用户对象）。"""
        return self._request("DELETE", f"/users/{user_id}")

    # ---------- 认证相关 ----------
    def login(self, username: str, password: str) -> requests.Response:
        """POST /auth/login —— 登录获取 token。"""
        return self._request(
            "POST", "/auth/login", json={"username": username, "password": password}
        )

    # ---------- 资源相关 ----------
    def list_products(self, limit: int = 5, skip: int = 0) -> requests.Response:
        """GET /products —— 分页查询商品。"""
        return self._request(
            "GET", "/products", params={"limit": limit, "skip": skip}
        )

    # ---------- 延迟响应 ----------
    def delayed_response(self, delay: int = 3) -> requests.Response:
        """GET /users?delay=N —— 模拟延迟响应，用于性能测试。"""
        return self._request("GET", "/users", params={"delay": delay})
