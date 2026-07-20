"""dummyjson.com API 接口测试：覆盖用户 CRUD、认证、分页、延迟等场景。

被测服务：https://dummyjson.com（公开电商模拟 API，无需 Key）
"""
import time
import pytest
import allure
from data.test_data import (
    API_USER_PAYLOAD,
    API_UPDATE_PAYLOAD,
    API_LOGIN_VALID,
    API_LOGIN_INVALID,
)


@allure.epic("dummyjson.com API 测试")
@allure.feature("用户管理接口")
@pytest.mark.api
@pytest.mark.smoke
class TestUserAPI:
    @allure.story("查询用户")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("GET /users 返回分页用户列表")
    def test_list_users(self, api_client):
        with allure.step("请求用户列表 limit=5 skip=0"):
            resp = api_client.list_users(limit=5, skip=0)

        with allure.step("断言状态码与响应结构"):
            assert resp.status_code == 200
            data = resp.json()
            assert "users" in data
            assert "total" in data
            assert "skip" in data
            assert "limit" in data
            assert len(data["users"]) == 5
            assert data["skip"] == 0
            assert data["limit"] == 5

    @allure.story("查询用户")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("GET /users/{id} 返回单个用户")
    def test_get_single_user(self, api_client):
        with allure.step("查询 id=1 的用户"):
            resp = api_client.get_user(1)

        with allure.step("断言用户信息字段"):
            assert resp.status_code == 200
            user = resp.json()
            assert user["id"] == 1
            assert "firstName" in user
            assert "lastName" in user
            assert "email" in user

    @allure.story("查询用户")
    @allure.severity(allure.severity_level.MINOR)
    @allure.title("GET 不存在的用户应返回404")
    def test_get_nonexistent_user(self, api_client):
        resp = api_client.get_user(999999)
        assert resp.status_code == 404
        assert "message" in resp.json()

    @allure.story("创建用户")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("POST /users/add 创建用户成功")
    def test_create_user(self, api_client):
        with allure.step("创建用户"):
            resp = api_client.create_user(API_USER_PAYLOAD)

        with allure.step("断言创建结果"):
            assert resp.status_code == 201
            data = resp.json()
            assert data["firstName"] == API_USER_PAYLOAD["firstName"]
            assert data["lastName"] == API_USER_PAYLOAD["lastName"]
            assert "id" in data

    @allure.story("更新用户")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("PUT 更新用户 lastName 字段")
    def test_update_user(self, api_client):
        with allure.step("更新 id=2 的用户"):
            resp = api_client.update_user(2, API_UPDATE_PAYLOAD)

        with allure.step("断言更新结果"):
            assert resp.status_code == 200
            data = resp.json()
            assert data["lastName"] == API_UPDATE_PAYLOAD["lastName"]

    @allure.story("删除用户")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("DELETE 用户返回被删用户对象")
    def test_delete_user(self, api_client):
        with allure.step("删除 id=3 的用户"):
            resp = api_client.delete_user(3)

        with allure.step("断言删除返回 200 + 用户对象"):
            assert resp.status_code == 200
            data = resp.json()
            assert "id" in data
            assert data["id"] == 3


@allure.epic("dummyjson.com API 测试")
@allure.feature("认证接口")
@pytest.mark.api
@pytest.mark.regression
class TestAuthAPI:
    @allure.story("登录成功")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("正确账号登录返回 accessToken")
    def test_login_success(self, api_client):
        with allure.step("使用有效账号登录"):
            resp = api_client.login(
                API_LOGIN_VALID["username"], API_LOGIN_VALID["password"]
            )

        with allure.step("断言返回 token"):
            assert resp.status_code == 200
            data = resp.json()
            assert "accessToken" in data
            assert data["accessToken"]  # 非空
            assert "username" in data

    @allure.story("登录失败")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("错误密码登录应返回400")
    def test_login_failed(self, api_client):
        with allure.step("使用错误密码登录"):
            resp = api_client.login(
                API_LOGIN_INVALID["username"], API_LOGIN_INVALID["password"]
            )

        with allure.step("断言返回 400 + 错误信息"):
            assert resp.status_code == 400
            data = resp.json()
            assert "message" in data
            assert data["message"]  # 非空


@allure.epic("dummyjson.com API 测试")
@allure.feature("商品与资源接口")
@pytest.mark.api
@pytest.mark.regression
class TestProductAPI:
    @allure.story("查询商品")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("GET /products 返回分页商品列表")
    def test_list_products(self, api_client):
        with allure.step("请求商品列表 limit=10"):
            resp = api_client.list_products(limit=10, skip=0)

        with allure.step("断言商品列表结构"):
            assert resp.status_code == 200
            data = resp.json()
            assert "products" in data
            assert "total" in data
            assert len(data["products"]) == 10
            # 每个商品应含关键字段
            product = data["products"][0]
            assert "id" in product
            assert "title" in product
            assert "price" in product


@allure.epic("dummyjson.com API 测试")
@allure.feature("性能与边界")
@pytest.mark.api
@pytest.mark.slow
class TestAPIPerformance:
    @allure.story("延迟响应")
    @allure.severity(allure.severity_level.MINOR)
    @allure.title("带 delay 参数的接口应在合理时间内返回")
    def test_delayed_response(self, api_client):
        with allure.step("请求带 delay=3 参数的接口并计时"):
            start = time.time()
            resp = api_client.delayed_response(delay=3)
            elapsed = time.time() - start

        with allure.step("断言响应成功且未超时"):
            assert resp.status_code == 200
            # delay 由服务端控制，可能不完全生效；只验证未超时即可
            assert elapsed < 10.0, f"响应超时: {elapsed:.2f}s"
