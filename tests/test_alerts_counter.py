import allure
import pytest
from playwright.sync_api import expect

from src.config import UI_TIMEOUT_MS
from src.dashboard_page import DashboardPage


@allure.feature("Панель управления помпой")
@allure.story("Счётчик тревог")
@allure.title("При глюкозе {glucose} ммоль/л счётчик тревог увеличивается на единицу")
@pytest.mark.parametrize(
    "glucose",
    [
        pytest.param(4.5, id="low-threshold"),
        pytest.param(10, id="high-threshold"),
    ],
)
def test_alerts_counter_increases(dashboard_page: DashboardPage, glucose: int | float) -> None:
    with allure.step("Считать начальное количество тревог"):
        before = dashboard_page.get_alerts_count()

    with allure.step(f"Отправить глюкозу {glucose} ммоль/л через Devpanel"):
        dashboard_page.send_glucose(glucose)

    with allure.step(f"Проверить увеличение счётчика тревог с {before} до {before + 1}"):
        expect(
            dashboard_page.alerts_counter,
            f"При глюкозе {glucose} ммоль/л счётчик тревог должен вырасти с {before} до {before + 1}",
        ).to_have_text(str(before + 1), timeout=UI_TIMEOUT_MS)


@allure.feature("Панель управления помпой")
@allure.story("Счётчик тревог")
@allure.title("При глюкозе {glucose} ммоль/л в пределах нормы счётчик тревог не меняется")
@pytest.mark.parametrize(
    "glucose",
    [
        pytest.param(4.6, id="above-low-threshold"),
        pytest.param(9.9, id="below-high-threshold"),
    ],
)
def test_alerts_counter_unchanged(dashboard_page: DashboardPage, glucose: float) -> None:
    with allure.step("Считать начальное количество тревог"):
        before = dashboard_page.get_alerts_count()

    with allure.step(f"Отправить глюкозу {glucose} ммоль/л через Devpanel"):
        dashboard_page.send_glucose(glucose)

    with allure.step("Дождаться отображения нового измерения"):
        expect(
            dashboard_page.glucose_value,
            f"Не дождались обновления панели после отправки {glucose} ммоль/л",
        ).to_have_text(str(glucose), timeout=UI_TIMEOUT_MS)
    with allure.step(f"Проверить, что количество тревог осталось равным {before}"):
        after = dashboard_page.get_alerts_count_after_measurement()
        assert after == before, (
            f"При глюкозе {glucose} ммоль/л счётчик тревог изменился с {before} до {after}"
        )
