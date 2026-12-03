# Author : Gowthami Ankem
# Created Date : 2026-11-30

import pytest
import allure
from pages.List_View.ListView_Departed_FlightSearch_Page import (
    ListView_Departed_FlightSearch_Page
)
from utils.logger import get_logger

logger = get_logger(__name__)


@pytest.mark.smoke
def test_ListView_Departed_FlightSearch(logged_in_page):
    """
    ==============  INTRODUCTION ================
    Test Scenario: Validation of Flight Search in Departed Tab.

    Steps:
    1. Authenticate / Login to application (managed via logged_in_page fixture).
    2. Navigate to Flights List View dashboard.
    3. Select Departed tab.
    4. Run positive search (valid flight number), negative search (non-existent flight),
       and clear search to verify list restoration.
    """
    logger.info("Starting Departed Flight Search Validation Test")

    flight_search_page = ListView_Departed_FlightSearch_Page(logged_in_page)

    with allure.step("Step 1: Navigate to Flights List View Dashboard"):
        flight_search_page.navigate_to_list_view_page()

    with allure.step("Step 2: Select Departed Tab"):
        flight_search_page.select_departed_flights()

    with allure.step("Step 3: Validate Flight Search Workflow in Departed Tab"):
        result = flight_search_page.validate_departed_flight_search()

    if not result.get("skipped"):
        assert result["primary_result_count"] > 0, "Expected matching results for valid flight search"
        assert result["restored_count"] > 0, "Expected departed flights list to restore after clearing search"

    logger.info("Departed Flight Search Validation Test completed successfully")
