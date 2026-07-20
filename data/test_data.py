"""测试数据集中管理：用例与数据分离，便于维护与扩展。"""
import os
from dotenv import load_dotenv

load_dotenv()

# ---------- 被测站点 ----------
BASE_URL_UI = "https://www.saucedemo.com"
BASE_URL_API = "https://dummyjson.com"

# ---------- Swag Labs 登录账号（公开 demo 数据） ----------
SAUCE_USERS = {
    "standard": {
        "username": "standard_user",
        "password": "secret_sauce",
        "desc": "正常用户，能完成完整购物流程",
    },
    "locked": {
        "username": "locked_out_user",
        "password": "secret_sauce",
        "desc": "被锁定用户，登录应失败",
    },
    "problem": {
        "username": "problem_user",
        "password": "secret_sauce",
        "desc": "问题用户，商品图片会加载异常",
    },
    "invalid": {
        "username": "invalid_user_xxx",
        "password": "wrong_password",
        "desc": "无效账号，用于负向测试",
    },
}

# ---------- 商品数据（用于断言） ----------
EXPECTED_PRODUCTS = [
    "Sauce Labs Backpack",
    "Sauce Labs Bike Light",
    "Sauce Labs Bolt T-Shirt",
    "Sauce Labs Fleece Jacket",
    "Sauce Labs Onesie",
    "Test.allTheThings() T-Shirt (Red)",
]

# ---------- API 测试数据（dummyjson.com） ----------
# 创建用户请求体（dummyjson 用户字段：firstName / lastName / age 等）
API_USER_PAYLOAD = {
    "firstName": "大伍",
    "lastName": "Liu",
    "age": 28,
}

# 更新用户请求体
API_UPDATE_PAYLOAD = {
    "lastName": "UpdatedLastName",
}

# dummyjson 内置测试账号（公开 demo 数据）
API_LOGIN_VALID = {
    "username": "emilys",
    "password": "emilyspass",
}

API_LOGIN_INVALID = {
    "username": "emilys",
    "password": "wrong_password_xxx",
}
