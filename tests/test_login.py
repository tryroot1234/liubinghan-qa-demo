"""登录功能测试：覆盖正常登录、负向登录、锁定用户等场景。"""
import pytest
import allure
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from data.test_data import SAUCE_USERS, BASE_URL_UI


@allure.epic("Swag Labs 电商")
@allure.feature("登录模块")
@pytest.mark.ui
@pytest.mark.smoke
class TestLogin:
    @allure.story("正常登录")
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title("标准用户成功登录跳转商品页")
    def test_standard_user_login_success(self, page, base_page_ui):
        with allure.step("打开登录页并断言页面加载"):
            login_page = LoginPage(page)
            login_page.should_be_on_login_page(BASE_URL_UI)

        with allure.step("使用标准用户凭证登录"):
            user = SAUCE_USERS["standard"]
            result = login_page.login_as(user["username"], user["password"])

        with allure.step("断言跳转至商品页"):
            assert isinstance(result, ProductsPage), "应跳转至商品页"
            result.should_be_on_products_page(BASE_URL_UI)

    @allure.story("负向登录")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("无效账号登录应显示错误提示")
    def test_invalid_user_login_failed(self, page, base_page_ui):
        with allure.step("使用无效凭证登录"):
            user = SAUCE_USERS["invalid"]
            login_page = LoginPage(page)
            result = login_page.login_as(user["username"], user["password"])

        with allure.step("断言停留在登录页并显示错误"):
            assert isinstance(result, LoginPage), "应停留在登录页"
            login_page.should_see_error("Username and password do not match")

    @allure.story("负向登录")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("锁定用户登录应显示锁定提示")
    def test_locked_user_login(self, page, base_page_ui):
        with allure.step("使用锁定用户凭证登录"):
            user = SAUCE_USERS["locked"]
            login_page = LoginPage(page)
            result = login_page.login_as(user["username"], user["password"])

        with allure.step("断言显示锁定错误"):
            assert isinstance(result, LoginPage), "应停留在登录页"
            login_page.should_see_error("Sorry, this user has been locked out")

    @allure.story("空值校验")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("不输入用户名直接登录应提示必填")
    def test_empty_username(self, page, base_page_ui):
        login_page = LoginPage(page)
        login_page.fill(login_page.password_input, "secret_sauce", "密码")
        login_page.click(login_page.login_button, "登录按钮")
        login_page.should_see_error("Username is required")

    @allure.story("登出")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("登录后可成功登出回到登录页")
    def test_logout(self, page, base_page_ui):
        with allure.step("登录标准用户"):
            user = SAUCE_USERS["standard"]
            products_page = LoginPage(page).login_as(user["username"], user["password"])

        with allure.step("登出"):
            login_page = products_page.logout(BASE_URL_UI)

        with allure.step("断言回到登录页"):
            login_page.should_be_on_login_page(BASE_URL_UI)
