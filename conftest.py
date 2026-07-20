"""全局 conftest.py —— pytest fixtures 与浏览器配置。

设计要点：
- 浏览器作为 fixture 注入，用例无需自己创建/销毁
- 复用 pytest-playwright 提供的 --headed / --browser 选项，不重复注册
- 支持 UI / API 双栈测试：page fixture 用于 UI，api_client fixture 用于 API
- 失败时自动截图并附加到 Allure 报告
"""
import pytest
import allure
from playwright.sync_api import Page
from api.dummyjson_client import DummyJsonClient
from data.test_data import BASE_URL_UI, BASE_URL_API


# ---------- 业务 fixtures ----------
@pytest.fixture(scope="function")
def base_page_ui(page: Page):
    """打开 UI 测试站点首页，并设置合理超时。"""
    page.set_default_timeout(15000)
    page.set_default_navigation_timeout(30000)
    page.goto(BASE_URL_UI)
    return page


@pytest.fixture(scope="session")
def api_client():
    """返回 API 测试客户端实例。"""
    return DummyJsonClient(BASE_URL_API)


# ---------- 钩子：失败截图 ----------
@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """用例失败时自动截图并附加到 Allure。"""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            try:
                screenshot_bytes = page.screenshot(full_page=True)
                allure.attach(
                    screenshot_bytes,
                    name="failure_screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
                html_content = page.content()
                allure.attach(
                    html_content,
                    name="failure_page_source",
                    attachment_type=allure.attachment_type.HTML,
                )
            except Exception:
                pass
