"""商品列表页 Page Object。"""
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage
from pages.cart_page import CartPage


class ProductsPage(BasePage):
    PATH = "/inventory.html"
    PAGE_IDENTIFIER = ("class", "inventory_list")

    # ---------- 元素定位器 ----------
    @property
    def title(self) -> Locator:
        return self.page.locator(".title")

    @property
    def product_items(self) -> Locator:
        return self.page.locator(".inventory_item")

    @property
    def cart_badge(self) -> Locator:
        return self.page.locator(".shopping_cart_badge")

    @property
    def cart_link(self) -> Locator:
        return self.page.locator(".shopping_cart_link")

    @property
    def menu_button(self) -> Locator:
        return self.page.locator("#react-burger-menu-btn")

    @property
    def logout_link(self) -> Locator:
        return self.page.locator("#logout_sidebar_link")

    # ---------- 业务操作 ----------
    def get_product_names(self) -> list[str]:
        names = self.page.locator(".inventory_item_name").all_inner_texts()
        self.log.info(f"获取商品列表: {len(names)} 个商品")
        return names

    def add_to_cart(self, product_name: str) -> "ProductsPage":
        """根据商品名加购。Sauce demo 用 data-test="add-to-cart-{slug}"。"""
        slug = product_name.lower().replace(" ", "-").replace("(", "").replace(")", "")
        # 简化匹配：用文字定位按钮
        add_btn = self.page.locator(
            f".inventory_item:has-text('{product_name}') button[data-test*='add-to-cart']"
        )
        self.click(add_btn, f"加购[{product_name}]")
        return self

    def add_multiple(self, product_names: list[str]) -> "ProductsPage":
        for name in product_names:
            self.add_to_cart(name)
        return self

    def get_cart_count(self) -> int:
        if not self.cart_badge.is_visible():
            return 0
        return int(self.cart_badge.inner_text())

    def go_to_cart(self) -> CartPage:
        self.click(self.cart_link, "购物车图标")
        self.page.wait_for_url("**/cart.html", timeout=5000)
        return CartPage(self.page)

    def logout(self, base_url: str) -> "LoginPage":
        from pages.login_page import LoginPage
        self.click(self.menu_button, "菜单按钮")
        self.page.wait_for_selector("#logout_sidebar_link", state="visible")
        self.click(self.logout_link, "退出登录")
        self.page.wait_for_url(f"{base_url}/", timeout=5000)
        return LoginPage(self.page)

    # ---------- 断言 ----------
    def should_be_on_products_page(self, base_url: str) -> "ProductsPage":
        self.should_have_url(f"{base_url}{self.PATH}")
        self.should_be_visible(self.title, "页面标题")
        self.should_have_text(self.title, "Products")
        return self

    def should_have_cart_count(self, expected: int) -> "ProductsPage":
        if expected == 0:
            expect(self.cart_badge).to_be_hidden()
        else:
            expect(self.cart_badge).to_have_text(str(expected))
        return self
