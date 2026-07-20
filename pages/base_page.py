"""Page Object 基类：所有页面对象继承此类，封装通用操作。

设计原则：
- 元素定位器与操作方法分离，定位器变化时只改一处
- 每个操作返回页面对象自身或新页面对象，支持链式调用
- 关键操作带日志，便于排查
"""
from typing import Self
from playwright.sync_api import Page, Locator, expect
from utils.logger import get_logger


class BasePage:
    # 子类覆盖：页面 URL 后缀（拼到 base_url 后）
    PATH = ""
    # 子类覆盖：页面唯一标识元素（用于 wait_for_ready）
    PAGE_IDENTIFIER: tuple[str, str] | None = None

    def __init__(self, page: Page):
        self.page = page
        self.log = get_logger(self.__class__.__name__)

    # ---------- 导航 ----------
    def open(self, base_url: str) -> Self:
        url = f"{base_url}{self.PATH}".rstrip("/")
        self.log.info(f"打开页面: {url}")
        self.page.goto(url)
        self.wait_for_ready()
        return self

    def wait_for_ready(self) -> Self:
        if self.PAGE_IDENTIFIER:
            by, value = self.PAGE_IDENTIFIER
            self.page.wait_for_selector(value, state="visible")
        return self

    # ---------- 元素操作 ----------
    def click(self, locator: Locator, description: str = "") -> Self:
        self.log.info(f"点击: {description or locator}")
        locator.click()
        return self

    def fill(self, locator: Locator, text: str, description: str = "") -> Self:
        self.log.info(f"输入[{description}]: {text}")
        locator.fill(text)
        return self

    def get_text(self, locator: Locator) -> str:
        return locator.inner_text()

    # ---------- 断言 ----------
    def should_be_visible(self, locator: Locator, description: str = "") -> Self:
        self.log.info(f"断言可见: {description or locator}")
        expect(locator).to_be_visible()
        return self

    def should_have_text(self, locator: Locator, expected: str) -> Self:
        expect(locator).to_have_text(expected)
        return self

    def should_have_url(self, expected_url: str) -> Self:
        expect(self.page).to_have_url(expected_url)
        return self
