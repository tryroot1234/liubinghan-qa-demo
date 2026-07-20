"""购物流程测试：覆盖加购、购物车、结算下单完整链路。"""
import pytest
import allure
from pages.login_page import LoginPage
from data.test_data import SAUCE_USERS, EXPECTED_PRODUCTS, BASE_URL_UI


@allure.epic("Swag Labs 电商")
@allure.feature("购物流程")
@pytest.mark.ui
@pytest.mark.regression
class TestShopping:
    @allure.story("商品浏览")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("商品列表应包含全部6个商品")
    def test_product_list(self, page, base_page_ui):
        with allure.step("登录标准用户"):
            LoginPage(page).login_as(
                SAUCE_USERS["standard"]["username"],
                SAUCE_USERS["standard"]["password"],
            )

        with allure.step("获取商品列表并断言"):
            from pages.products_page import ProductsPage
            products_page = ProductsPage(page)
            names = products_page.get_product_names()
            assert names == EXPECTED_PRODUCTS, f"商品列表不符: {names}"

    @allure.story("加购")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("加购后购物车数量应正确更新")
    def test_add_to_cart(self, page, base_page_ui):
        with allure.step("登录"):
            from pages.products_page import ProductsPage
            products_page = LoginPage(page).login_as(
                SAUCE_USERS["standard"]["username"],
                SAUCE_USERS["standard"]["password"],
            )

        with allure.step("加购2个商品"):
            to_add = [EXPECTED_PRODUCTS[0], EXPECTED_PRODUCTS[2]]
            products_page.add_multiple(to_add)

        with allure.step("断言购物车角标显示2"):
            assert products_page.get_cart_count() == 2

    @allure.story("完整下单")
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title("完整购物流程：登录→加购→结算→下单成功")
    def test_complete_purchase(self, page, base_page_ui):
        with allure.step("登录"):
            from pages.products_page import ProductsPage
            products_page = LoginPage(page).login_as(
                SAUCE_USERS["standard"]["username"],
                SAUCE_USERS["standard"]["password"],
            )

        with allure.step("加购1个商品"):
            products_page.add_to_cart(EXPECTED_PRODUCTS[0])
            assert products_page.get_cart_count() == 1

        with allure.step("进入购物车并断言商品存在"):
            cart_page = products_page.go_to_cart()
            cart_page.should_have_items(1)
            assert EXPECTED_PRODUCTS[0] in cart_page.get_item_names()

        with allure.step("结算下单"):
            cart_page.checkout("Binghan", "Liu", "310000")

        with allure.step("断言下单成功"):
            cart_page.should_see_order_complete()

    @allure.story("购物车管理")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("购物车移除商品后数量应减少")
    def test_remove_from_cart(self, page, base_page_ui):
        with allure.step("登录并加购2个商品"):
            from pages.products_page import ProductsPage
            products_page = LoginPage(page).login_as(
                SAUCE_USERS["standard"]["username"],
                SAUCE_USERS["standard"]["password"],
            )
            products_page.add_multiple([EXPECTED_PRODUCTS[0], EXPECTED_PRODUCTS[1]])
            assert products_page.get_cart_count() == 2

        with allure.step("进入购物车并移除一个商品"):
            cart_page = products_page.go_to_cart()
            cart_page.remove_item(EXPECTED_PRODUCTS[0])

        with allure.step("断言只剩1个商品"):
            cart_page.should_have_items(1)
