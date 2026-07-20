"""购物车页 Page Object。"""
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "/cart.html"
    PAGE_IDENTIFIER = ("class", "cart_list")

    @property
    def title(self) -> Locator:
        return self.page.locator(".title")

    @property
    def cart_items(self) -> Locator:
        return self.page.locator(".cart_item")

    @property
    def checkout_button(self) -> Locator:
        return self.page.locator("#checkout")

    @property
    def continue_shopping_button(self) -> Locator:
        return self.page.locator("#continue-shopping")

    @property
    def first_name_input(self) -> Locator:
        return self.page.locator("#first-name")

    @property
    def last_name_input(self) -> Locator:
        return self.page.locator("#last-name")

    @property
    def postal_code_input(self) -> Locator:
        return self.page.locator("#postal-code")

    @property
    def continue_button(self) -> Locator:
        return self.page.locator("#continue")

    @property
    def finish_button(self) -> Locator:
        return self.page.locator("#finish")

    @property
    def complete_header(self) -> Locator:
        return self.page.locator(".complete-header")

    # ---------- 业务操作 ----------
    def get_item_names(self) -> list[str]:
        names = self.page.locator(".inventory_item_name").all_inner_texts()
        self.log.info(f"购物车商品: {names}")
        return names

    def remove_item(self, product_name: str) -> "CartPage":
        btn = self.page.locator(
            f".cart_item:has-text('{product_name}') button[data-test*='remove']"
        )
        self.click(btn, f"移除[{product_name}]")
        return self

    def checkout(self, first_name: str, last_name: str, zip_code: str) -> "CartPage":
        self.click(self.checkout_button, "结算按钮")
        self.page.wait_for_url("**/checkout-step-one.html", timeout=5000)
        self.fill(self.first_name_input, first_name, "名")
        self.fill(self.last_name_input, last_name, "姓")
        self.fill(self.postal_code_input, zip_code, "邮编")
        self.click(self.continue_button, "继续")
        self.page.wait_for_url("**/checkout-step-two.html", timeout=5000)
        self.click(self.finish_button, "完成订单")
        self.page.wait_for_url("**/checkout-complete.html", timeout=5000)
        return self

    # ---------- 断言 ----------
    def should_be_on_cart_page(self, base_url: str) -> "CartPage":
        self.should_have_url(f"{base_url}{self.PATH}")
        self.should_have_text(self.title, "Your Cart")
        return self

    def should_have_items(self, expected_count: int) -> "CartPage":
        expect(self.cart_items).to_have_count(expected_count)
        return self

    def should_see_order_complete(self) -> "CartPage":
        self.should_be_visible(self.complete_header, "订单完成标题")
        self.should_have_text(self.complete_header, "Thank you for your order!")
        return self
