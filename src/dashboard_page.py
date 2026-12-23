from contextlib import suppress

import allure
from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from src.config import ALERTS_COUNTER_TIMEOUT_MS, DASHBOARD_URL, UI_TIMEOUT_MS


class DashboardPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.pump = page.get_by_role("main").get_by_role("textbox")
        self.apply_button = page.get_by_role("button", name="Применить")
        self.glucose_input = page.get_by_role("textbox", name="Значение глюкозы")
        self.send_button = page.get_by_role("button", name="Отправить")

        glucose_card = page.get_by_role("region", name="Текущий уровень глюкозы")
        self.glucose_value = glucose_card.locator(".glucose-value")
        self.glucose_level = glucose_card.locator(".glucose-level-label")
        self.alerts_link = page.get_by_role("link", name="Тревоги")
        self.alerts_counter = self.alerts_link.locator("#alarms")

    @allure.step("Открыть панель управления")
    def open(self) -> None:
        self.page.goto(DASHBOARD_URL)

    @allure.step("Выбрать помпу {pump_id}")
    def select_pump(self, pump_id: str) -> None:
        self.pump.fill(pump_id)
        self.apply_button.click()

    @allure.step("Обновить страницу панели управления")
    def refresh(self) -> None:
        self.page.reload()
        self.glucose_value.wait_for(timeout=UI_TIMEOUT_MS)

    @allure.step("Отправить глюкозу {value} ммоль/л через Devpanel")
    def send_glucose(self, value: int | float) -> None:
        self.glucose_input.fill(str(value))
        self.send_button.click()

    def _read_alerts_count(self) -> int:
        self.alerts_link.wait_for(timeout=UI_TIMEOUT_MS)
        if not self.alerts_counter.is_visible():
            return 0
        return int(self.alerts_counter.inner_text())

    @allure.step("Считать текущее количество тревог")
    def get_alerts_count(self) -> int:
        return self._read_alerts_count()

    @allure.step("Считать количество тревог после измерения")
    def get_alerts_count_after_measurement(self) -> int:
        with suppress(PlaywrightTimeoutError):
            self.alerts_counter.wait_for(timeout=ALERTS_COUNTER_TIMEOUT_MS)
        return self._read_alerts_count()
