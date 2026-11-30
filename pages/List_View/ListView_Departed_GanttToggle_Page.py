# Author : Gowthami Ankem
# Created Date : 2026-11-30

"""
==============  INTRODUCTION ================
Page Object: ListView_Departed_GanttToggle_Page
Description: Validates toggling between List View and Gantt View in the Departed tab
             of Flights List View. Toggles the Gantt View switch ON, clicks a departed flight card
             to render the Gantt timeline UI, verifies Gantt View is displayed, and toggles
             Gantt View OFF to cleanly restore List View.
"""

import allure
import pytest
from playwright.sync_api import Page, Locator, expect, TimeoutError
from pages.Common_Base_Page.Base_Page import BasePage
from utils.logger import get_logger

logger = get_logger(__name__)


class ListView_Departed_GanttToggle_Page(BasePage):

    # ==================== NAVIGATION LOCATORS ====================
    MENU = (
        "//span[@class='nav-icon']/i[normalize-space()='menu' or text()='menu'] | "
        "//mat-icon[normalize-space()='menu' or text()='menu'] | "
        "//span[contains(@class,'nav-icon')] | "
        "//button[contains(@aria-label, 'menu')]"
    )
    LIST_VIEW = (
        "//div[@role='button' and contains(@class,'nav-row')][.//span[normalize-space()='Flights']] | "
        "//span[normalize-space()='Flights'] | "
        "//div[contains(@class,'nav-row')]//span[contains(text(),'Flights')]"
    )
    DEPARTED_TAB = "//div[contains(text(),'Departed')]"
    FLIGHT_ROW_CARDS = "//mat-card[contains(@class,'listviewmatcard')]/div"
    NO_FLIGHTS_AVAILABLE = "//div[contains(text(),'No Flights Available')]"

    # ==================== GANTT VIEW LOCATORS ====================
    GANTT_VIEW_LABEL = "text='Gantt View'"
    GANTT_SWITCH = ".p-inputswitch"
    GANTT_ACTIVITY_HEADER = "Activity Name"
    GANTT_LEGEND_PLANNED = "Planned Activity"

    # ==================== LOADING SPINNERS ====================
    SPINNER_SELECTORS = [
        ".loading",
        ".spinner",
        ".mat-progress-spinner",
    ]

    # ==================== CONSTRUCTOR ====================
    def __init__(self, page: Page, base_url: str | None = None):
        super().__init__(page, base_url)
        self.page = page

    # ==================== SCREENSHOT HELPER ====================
    def attach_screenshot(self, name: str, full_page: bool = True):
        """Attaches a screenshot to the Allure report."""
        try:
            screenshot = self.page.screenshot(full_page=full_page)
            allure.attach(
                screenshot,
                name=name,
                attachment_type=allure.attachment_type.PNG
            )
            logger.info(f"Screenshot attached: {name}")
        except Exception as e:
            logger.warning(f"Failed to attach screenshot {name}: {e}")

    # ==================== LOADING SPINNERS ====================
    def wait_for_loading_to_finish(self, timeout: int = 90000):
        """Waits for any active loading spinners to disappear."""
        try:
            for selector in self.SPINNER_SELECTORS:
                spinners = self.page.locator(selector)
                for index in range(spinners.count()):
                    spinner = spinners.nth(index)
                    if spinner.is_visible():
                        expect(spinner).not_to_be_visible(timeout=timeout)
            logger.info("Loading completed successfully")
        except TimeoutError:
            self.attach_screenshot("spinner_timeout")
            logger.warning(f"Loading spinner did not disappear within {timeout} ms; continuing")

    # ==================== NAVIGATION ====================
    @allure.step("Navigate to Flights List View")
    def navigate_to_list_view_page(self):
        """Navigates to the Flights List View dashboard."""
        try:
            logger.info("Navigating to Flights List View")
            if self.page.locator(self.DEPARTED_TAB).is_visible():
                logger.info("Already on Flights List View dashboard")
                return

            menu = self.page.locator(self.MENU)
            expect(menu.first).to_be_visible(timeout=30000)
            menu.first.hover()
            self.page.wait_for_timeout(1000)

            list_view = self.page.locator(self.LIST_VIEW)
            if not list_view.first.is_visible():
                menu.first.click()
                self.page.wait_for_timeout(1000)

            expect(list_view.first).to_be_visible(timeout=15000)
            list_view.first.click()

            self.page.wait_for_load_state("domcontentloaded")
            self.page.wait_for_timeout(2000)
            self.wait_for_loading_to_finish()
            logger.info("List View loaded successfully")
        except Exception as e:
            self.attach_screenshot("list_view_load_failed")
            logger.error(f"Failed to open List View: {e}")
            raise

    # ==================== DEPARTED TAB ====================
    @allure.step("Select Departed Flights")
    def select_departed_flights(self):
        """Clicks the Departed tab and waits for flight cards or empty state."""
        try:
            departed = self.page.locator(self.DEPARTED_TAB)
            expect(departed.first).to_be_visible(timeout=15000)
            departed.first.click()

            self.page.wait_for_timeout(1500)
            self.wait_for_loading_to_finish()

            cards = self.page.locator(self.FLIGHT_ROW_CARDS)
            no_flights = self.page.locator(self.NO_FLIGHTS_AVAILABLE)

            if cards.count() > 0:
                expect(cards.first).to_be_visible(timeout=15000)
                logger.info(f"Departed flights loaded. Found {cards.count()} flight cards")
            elif no_flights.count() > 0 and no_flights.first.is_visible():
                logger.info("Departed tab loaded: 'No Flights Available' displayed")
            else:
                logger.info("Departed tab selected successfully")
        except Exception as e:
            self.attach_screenshot("departed_tab_failed")
            logger.error(f"Failed to select Departed tab: {e}")
            raise

    # ==================== GANTT TOGGLE HELPERS ====================
    def get_gantt_switch_locator(self) -> Locator:
        """Finds the Gantt View toggle switch or clickable slider element."""
        switch = self.page.locator(self.GANTT_SWITCH)
        if switch.count() > 0 and switch.first.is_visible():
            return switch.first

        gantt_label = self.page.locator(self.GANTT_VIEW_LABEL)
        expect(gantt_label.first).to_be_visible(timeout=10000)

        parent = gantt_label.first.locator("..")
        nested_switch = parent.locator("input, span, .switch, [class*='slider']")
        if nested_switch.count() > 0 and nested_switch.first.is_visible():
            return nested_switch.first

        return gantt_label.first

    def is_gantt_switch_on(self) -> bool:
        """Returns True if the Gantt View toggle switch is currently ON."""
        role_switch = self.page.get_by_role("switch")
        if role_switch.count() > 0:
            try:
                return role_switch.first.is_checked()
            except Exception:
                aria_checked = (role_switch.first.get_attribute("aria-checked") or "").lower()
                if aria_checked in ("true", "false"):
                    return aria_checked == "true"

        switch = self.page.locator(self.GANTT_SWITCH)
        if switch.count() > 0 and switch.first.is_visible():
            class_attr = switch.first.get_attribute("class") or ""
            if "p-inputswitch-checked" in class_attr:
                return True
            if switch.locator(".p-inputswitch-checked").count() > 0:
                return True
            nested_input = switch.first.locator("input")
            if nested_input.count() > 0:
                try:
                    return nested_input.first.is_checked()
                except Exception:
                    return (nested_input.first.get_attribute("aria-checked") or "").lower() == "true"
        return False

    @allure.step("Click Departed Flight Card in Gantt View")
    def click_flight_card(self, index: int = 0):
        """Clicks a departed flight card so the expanded Gantt View UI renders."""
        cards = self.page.locator(self.FLIGHT_ROW_CARDS)
        expect(cards.nth(index)).to_be_visible(timeout=15000)
        try:
            cards.nth(index).scroll_into_view_if_needed(timeout=5000)
        except Exception:
            pass
        cards.nth(index).click(timeout=15000)
        logger.info(f"Clicked departed flight card {index + 1} to inspect Gantt View UI")
        self.page.wait_for_timeout(2000)
        self.wait_for_loading_to_finish()

    @allure.step("Toggle Gantt View ON and Click Flight to View Gantt UI")
    def switch_to_gantt_view(self) -> dict:
        """
        Enables Gantt View via toggle switch, clicks a departed flight card,
        and verifies the Gantt View UI is displayed.
        """
        logger.info("Switching to Gantt View")
        switch = self.get_gantt_switch_locator()
        expect(switch).to_be_visible(timeout=10000)

        if not self.is_gantt_switch_on():
            switch.click()
            self.page.wait_for_timeout(1500)
            self.wait_for_loading_to_finish()

        assert self.is_gantt_switch_on(), "Gantt View toggle switch did not turn ON after clicking"

        cards = self.page.locator(self.FLIGHT_ROW_CARDS)
        no_flights = self.page.locator(self.NO_FLIGHTS_AVAILABLE)

        if cards.count() == 0:
            if no_flights.count() > 0 and no_flights.first.is_visible():
                logger.info("Departed tab has 'No Flights Available' in Gantt View")
                self.attach_screenshot("gantt_view_no_flights")
                return {"gantt_visible": self.is_gantt_switch_on(), "empty_state": True}
            pytest.fail("No departed flight cards available to click after switching to Gantt View")

        # Click on a flight card so the Gantt View UI change renders
        self.click_flight_card(index=0)

        gantt_header = self.page.get_by_text(self.GANTT_ACTIVITY_HEADER, exact=True)
        expect(gantt_header.first).to_be_visible(timeout=15000)

        planned_legend = self.page.get_by_text(self.GANTT_LEGEND_PLANNED, exact=True)
        expect(planned_legend.first).to_be_visible(timeout=10000)

        logger.info("Gantt Chart View UI ('Activity Name' & legend) is visible after clicking flight")

        self.attach_screenshot("gantt_view_active")
        logger.info("Gantt View successfully activated and flight Gantt UI verified")
        return {"gantt_visible": True, "empty_state": False}

    @allure.step("Toggle Gantt View OFF (Switch back to List View)")
    def switch_back_to_list_view(self) -> int:
        """Clicks toggle switch again to disable Gantt View and restore standard List View."""
        logger.info("Switching back to List View")
        switch = self.get_gantt_switch_locator()
        expect(switch).to_be_visible(timeout=10000)

        if self.is_gantt_switch_on():
            switch.click()
            self.page.wait_for_timeout(2000)
            self.wait_for_loading_to_finish()

        assert not self.is_gantt_switch_on(), "Gantt View toggle switch did not turn OFF after clicking"

        gantt_legend = self.page.get_by_text(self.GANTT_LEGEND_PLANNED, exact=True)
        if gantt_legend.count() > 0 and gantt_legend.first.is_visible():
            expect(gantt_legend.first).not_to_be_visible(timeout=10000)

        cards = self.page.locator(self.FLIGHT_ROW_CARDS)
        no_flights = self.page.locator(self.NO_FLIGHTS_AVAILABLE)

        has_cards = cards.count() > 0
        has_empty_state = no_flights.count() > 0 and no_flights.first.is_visible()

        assert has_cards or has_empty_state, (
            "Expected List View cards or empty state after toggling back, but none found"
        )

        if has_cards:
            expect(cards.first).to_be_visible(timeout=15000)

        self.attach_screenshot("list_view_restored")
        logger.info("List View successfully restored from Gantt View")
        return cards.count()

    # ==================== MAIN WORKFLOW ====================
    @allure.step("Validate Gantt View Toggle Workflow in Departed Tab")
    def validate_gantt_toggle_workflow(self) -> dict:
        """
        Executes full Gantt toggle verification in the Departed tab:
        1. Switches Gantt View toggle ON, clicks a flight card, and verifies Gantt UI renders.
        2. Switches Gantt View toggle OFF and verifies List View restores cleanly.
        """
        gantt_result = self.switch_to_gantt_view()
        restored_cards = self.switch_back_to_list_view()

        summary = {
            "gantt_visible": gantt_result["gantt_visible"],
            "empty_state": gantt_result["empty_state"],
            "restored_card_count": restored_cards,
        }
        logger.info(f"Departed Gantt Toggle validation summary: {summary}")
        return summary
