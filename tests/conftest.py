from collections.abc import Iterator
from uuid import uuid4

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from src.config import UI_TIMEOUT_MS
from src.dashboard_page import DashboardPage


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        with playwright.chromium.launch() as chromium:
            yield chromium


@pytest.fixture
def context(browser: Browser) -> Iterator[BrowserContext]:
    with browser.new_context() as context:
        context.set_default_timeout(UI_TIMEOUT_MS)
        yield context


@pytest.fixture
def page(context: BrowserContext) -> Page:
    return context.new_page()


@pytest.fixture
def pump_id() -> str:
    return f"ui-{uuid4().hex}"


@pytest.fixture
def dashboard_page(page: Page, pump_id: str) -> DashboardPage:
    dashboard = DashboardPage(page)
    dashboard.open()
    dashboard.select_pump(pump_id)
    dashboard.refresh()
    return dashboard
