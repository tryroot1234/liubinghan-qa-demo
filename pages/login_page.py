"""登录页 Page Object：封装 Swag Labs 登录页元素与操作。"""
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage
from pages.products_page import ProductsPage


class LoginPage(BasePage):
    PAGE_IDENTIFIER = ("id", "login-button")

    # ---------- 元素定位器 ----------
    @property
    def username_input(self) -> Locator:
        return self.page.locator("#user-name")

    @property
    def password_input(self) -> Locator:
        return self.page.locator("#password")

    @property
    def login_button(self) -> Locator:
        return self.page.locator("#login-button")

    @property
    def error_message(self) -> Locator:
        return self.page.locator("[data-test='error']")

    @property
    def logo(self) -> Locator:
        return self.page.locator(".login_logo")

    # ---------- 业务操作 ----------
    def login_as(self, username: str, password: str) -> "LoginPage | ProductsPage":
        """登录。成功返回 ProductsPage，失败返回自身（可断言错误信息）。"""
        self.log.info(f"尝试登录: username={username}")
        self.fill(self.username_input, username, "用户名")
        self.fill(self.password_input, password, "密码")
        self.click(self.login_button, "登录按钮")

        # 判断是否登录成功：URL 变化或出现错误信息
        if self.error_message.is_visible():
            self.log.warning(f"登录失败: {self.get_text(self.error_message)}")
            return self
        # 等待跳转
        self.page.wait_for_url("**/inventory.html", timeout=5000)
        self.log.info("登录成功，跳转至商品页")
        return ProductsPage(self.page)

    # ---------- 断言方法 ----------
    def should_be_on_login_page(self, base_url: str) -> "LoginPage":
        self.should_have_url(f"{base_url}/")
        self.should_be_visible(self.logo, "登录页 logo")
        return self

    def should_see_error(self, expected_text_contains: str) -> "LoginPage":
        self.should_be_visible(self.error_message, "错误提示")
        expect(self.error_message).to_contain_text(expected_text_contains)
        return self
