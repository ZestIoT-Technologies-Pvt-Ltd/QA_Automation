# Author : Gowthami Ankem
# Created Date : 2026-11-30

"""
==============  INTRODUCTION ================
Test Module: test_ListView_Departed_GanttToggle
Description: Test script to validate toggling between List View and Gantt View
             in the Departed tab of Flights List View.
             - Navigates to Flights List View and selects the Departed tab.
             - Toggles the Gantt View switch ON, clicks a departed flight card, and verifies
               the Gantt View UI renders.
             - Toggles the Gantt View switch OFF and verifies List View cards are restored.
"""

import pytest
import allure
from pages.List_View.ListView_Departed_GanttToggle_Page import (
    ListView_Departed_GanttToggle_Page
)
from utils.logger import get_logger

logger = get_logger(__name__)


@pytest.mark.smoke
def test_ListView_Departed_GanttToggle(page):
    """
    ==============  INTRODUCTION ================
    Test Scenario: Validation of Gantt View Toggle in Departed Tab.

    Steps:
    1. Authenticate / Login to application (managed via page fixture).
    2. Navigate to Flights List View dashboard.
    3. Select Departed tab.
    4. Toggle Gantt View ON, click on a departed flight card, and verify the Gantt UI is displayed.
    5. Toggle Gantt View OFF and verify standard List View is restored.
    """
    logger.info("Starting Departed Gantt View Toggle Validation Test")

    gantt_page = ListView_Departed_GanttToggle_Page(page)

    with allure.step("Step 1: Navigate to Flights List View Dashboard"):
        gantt_page.navigate_to_list_view_page()

    with allure.step("Step 2: Select Departed Tab"):
        gantt_page.select_departed_flights()

    with allure.step("Step 3: Toggle Gantt View ON, Click Flight Card, and Switch Back to List View"):
        result = gantt_page.validate_gantt_toggle_workflow()

    assert result["gantt_visible"], "Expected Gantt View to become active after toggling ON and clicking a flight"
    logger.info("Departed Gantt View Toggle Validation Test completed successfully")
