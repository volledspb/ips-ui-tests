import allure
import pytest
from playwright.sync_api import expect

from src.config import UI_TIMEOUT_MS
from src.dashboard_page import DashboardPage
from src.enums import GlucoseLevel


@allure.feature("Панель управления помпой")
@allure.story("Текущая глюкоза")
@allure.title("Глюкоза {glucose} ммоль/л: значение {expected_value} и подпись «{expected_level}»")
@pytest.mark.parametrize(
    ("glucose", "expected_value", "expected_level"),
    [
        pytest.param(4.4, "4.4", GlucoseLevel.LOW, id="below-low-threshold"),
        pytest.param(4.5, "4.5", GlucoseLevel.LOW, id="at-low-threshold"),
        pytest.param(4.6, "4.6", GlucoseLevel.NORMAL, id="above-low-threshold"),
        pytest.param(9.9, "9.9", GlucoseLevel.NORMAL, id="below-high-threshold"),
        pytest.param(10, "10.0", GlucoseLevel.HIGH, id="at-high-threshold"),
        pytest.param(10.1, "10.1", GlucoseLevel.HIGH, id="above-high-threshold"),
        pytest.param(3, "3.0", GlucoseLevel.LOW, id="inside-low-range"),
        pytest.param(6.23, "6.2", GlucoseLevel.NORMAL, id="inside-normal-range"),
        pytest.param(15, "15.0", GlucoseLevel.HIGH, id="inside-high-range"),
    ],
)
def test_current_glucose(
    dashboard_page: DashboardPage,
    glucose: int | float,
    expected_value: str,
    expected_level: GlucoseLevel,
) -> None:
    dashboard_page.send_glucose(glucose)

    with allure.step(f"Проверить значение текущей глюкозы: {expected_value} ммоль/л"):
        expect(
            dashboard_page.glucose_value,
            f"После отправки {glucose} ммоль/л ожидалось значение {expected_value}",
        ).to_have_text(expected_value, timeout=UI_TIMEOUT_MS)
    with allure.step(f"Проверить подпись «{expected_level}»"):
        expect(
            dashboard_page.glucose_level,
            f"Для глюкозы {glucose} ммоль/л ожидалась подпись «{expected_level}»",
        ).to_have_text(expected_level.value, timeout=UI_TIMEOUT_MS)
