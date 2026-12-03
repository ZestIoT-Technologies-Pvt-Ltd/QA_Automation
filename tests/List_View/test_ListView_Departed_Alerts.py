# Author : Gowthami Ankem
# Created Date : 2026-11-18

import pytest
import allure
from pages.List_View.ListView_Departed_Alerts_Page import ListView_Departed_Alerts_Page
from utils.logger import get_logger

logger = get_logger(__name__)


@pytest.mark.smoke
def test_ListView_Departed_Alerts(logged_in_page):
    """
    ==============  INTRODUCTION ================
    Test Scenario: Validation of Departed Flights Alerts and Status History.

    Steps:
    1. Log in to the application and open Flights List View dashboard.
    2. Select the Departed section tab.
    3. Check alert details (message & criticality) and status history in the popup.
    """
    logger.info("Starting Departed Section Alerts Validation Test")

    alerts_page = ListView_Departed_Alerts_Page(logged_in_page)

    with allure.step("Step 1: Navigate to Flights List View Dashboard"):
        alerts_page.navigate_to_list_view_page()

    with allure.step("Step 2: Select Departed Section"):
        alerts_page.select_departed_flights()

    with allure.step("Step 3: Validate Alerts for Departed Flights"):
        alerts_page.validate_departed_flights_alerts()

    logger.info("Departed Section Alerts Validation Test completed successfully")
