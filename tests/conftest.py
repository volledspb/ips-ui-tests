from collections.abc import Iterator
from uuid import uuid4

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright
from playwright.sync_api import Error as PlaywrightError

from src.config import UI_TIMEOUT_MS
from src.dashboard_page import DashboardPage


@pytest.fixture(scope="session")
@allure.title("Запустить Chromium")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        with playwright.chromium.launch() as chromium:
            yield chromium


@pytest.fixture
@allure.title("Создать изолированный контекст браузера")
def context(browser: Browser) -> Iterator[BrowserContext]:
    with browser.new_context() as context:
        context.set_default_timeout(UI_TIMEOUT_MS)
        yield context


@pytest.fixture
@allure.title("Создать страницу браузера")
def page(context: BrowserContext) -> Page:
    return context.new_page()


@pytest.fixture
@allure.title("Сформировать уникальный идентификатор помпы")
def pump_id() -> str:
    return f"ui-{uuid4().hex}"


@pytest.fixture
@allure.title("Подготовить панель управления помпой")
def dashboard_page(page: Page, pump_id: str) -> DashboardPage:
    dashboard = DashboardPage(page)
    with allure.step("Открыть панель управления"):
        dashboard.open()
    with allure.step(f"Выбрать помпу {pump_id} и обновить страницу"):
        dashboard.select_pump(pump_id)
        dashboard.refresh()
    return dashboard


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item):
    report = yield
    if report.failed and report.when in ("setup", "call"):
        page = item.funcargs.get("page")
        if page is not None and not page.is_closed():
            try:
                screenshot = page.screenshot(full_page=True)
            except PlaywrightError as error:
                allure.attach(str(error), "Не удалось получить скриншот", allure.attachment_type.TEXT)
            else:
                allure.attach(screenshot, "Страница при падении", allure.attachment_type.PNG)
    return report
