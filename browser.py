from playwright.sync_api import sync_playwright
import random, time, contextlib
from typing import Tuple

class BrowserContext:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.pw = None
        self.browser = None
        self.ctx = None
        self.page = None

    def __enter__(self):
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(headless=self.headless)
        self.ctx = self.browser.new_context()
        self.page = self.ctx.new_page()
        return self

    def human_pause(self, lo: int, hi: int):
        time.sleep(random.uniform(lo, hi))

    def __exit__(self, exc_type, exc, tb):
        with contextlib.suppress(Exception):
            if self.ctx: self.ctx.close()
        with contextlib.suppress(Exception):
            if self.browser: self.browser.close()
        with contextlib.suppress(Exception):
            if self.pw: self.pw.stop()