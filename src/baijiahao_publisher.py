from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from src.schemas import Article


class BaijiahaoPublisher:
    def __init__(self, cookie_file: str, publish_url: str, headless: bool = False, delay_seconds: float = 1.0) -> None:
        self.cookie_file = cookie_file
        self.publish_url = publish_url
        self.headless = headless
        self.delay_seconds = delay_seconds

    def save_to_draft(self, article: Article) -> None:
        cookies = self._load_cookies(self.cookie_file)

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context()
            context.add_cookies(cookies)
            page = context.new_page()

            page.goto(self.publish_url, wait_until="domcontentloaded")
            self._sleep()

            self._fill_title(page, article.title)
            self._fill_content(page, article.content)
            self._click_save_draft(page)

            self._sleep(2.0)
            context.close()
            browser.close()

    @staticmethod
    def _load_cookies(cookie_path: str) -> list[dict]:
        file = Path(cookie_path)
        if not file.exists():
            raise FileNotFoundError(f"Cookie 文件不存在: {cookie_path}")

        cookies = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(cookies, list):
            raise ValueError("Cookie 文件内容必须为 JSON 数组")
        return cookies

    def _fill_title(self, page, title: str) -> None:
        selectors = [
            'input[placeholder*="标题"]',
            'input[placeholder*="请输入标题"]',
            'textarea[placeholder*="标题"]',
        ]
        self._fill_first_available(page, selectors, title, "标题输入框")

    def _fill_content(self, page, content: str) -> None:
        selectors = [
            '[contenteditable="true"]',
            '.ql-editor',
            '.ProseMirror',
        ]
        locator = self._get_first_locator(page, selectors, "正文编辑器")
        locator.click()
        locator.fill(content)
        self._sleep()

    def _click_save_draft(self, page) -> None:
        buttons = [
            'button:has-text("存草稿")',
            'button:has-text("保存草稿")',
            'span:has-text("存草稿")',
            'span:has-text("保存草稿")',
        ]
        for selector in buttons:
            locator = page.locator(selector)
            if locator.count() > 0:
                locator.first.click()
                self._sleep()
                return
        raise RuntimeError("未找到草稿按钮，请检查页面选择器")

    def _fill_first_available(self, page, selectors: list[str], value: str, name: str) -> None:
        locator = self._get_first_locator(page, selectors, name)
        locator.click()
        locator.fill(value)
        self._sleep()

    @staticmethod
    def _get_first_locator(page, selectors: list[str], name: str):
        for selector in selectors:
            locator = page.locator(selector)
            try:
                locator.first.wait_for(state="visible", timeout=2_000)
                return locator.first
            except PlaywrightTimeoutError:
                continue
        raise RuntimeError(f"未找到{name}，请检查页面结构是否更新")

    def _sleep(self, sec: float | None = None) -> None:
        time.sleep(sec if sec is not None else self.delay_seconds)
