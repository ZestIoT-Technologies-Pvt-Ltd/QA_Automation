# Author : Gowthami Ankem
# Created Date : 2026-11-30

"""
==============  INTRODUCTION ================
Page Object: ListView_Departed_FlightSearch_Page
Description: Validates Flight Search functionality in the Departed tab of Flights List View.
             Reads flight details from available departed flight cards, performs positive search
             using arrival/departure flight numbers, verifies filtered results, tests invalid search
             handling ('No Flights Available' / 0 cards), and clears search to restore the full list.
"""

import re
import allure
import pytest
from playwright.sync_api import Page, Locator, expect, TimeoutError
from pages.Common_Base_Page.Base_Page import BasePage
from utils.logger import get_logger

logger = get_logger(__name__)


class ListView_Departed_FlightSearch_Page(BasePage):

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

    # ==================== SEARCH & CARD LOCATORS ====================
    SEARCH_INPUT = "//div[contains(@class,'search_form')]//input[@name='query']"
    SEARCH_BUTTON = (
        "//div[contains(@class,'search_form')]//i[contains(@class,'pi-search')] | "
        "//div[@class='ng-star-inserted']//i[@ptooltip='Search']"
    )
    SEARCH_CLEAR_ICON = (
        "//div[contains(@class,'search_form')]//i[contains(@class,'pi-times') or contains(@class,'clear')] | "
        "//div[contains(@class,'search_form')]//mat-icon[normalize-space()='close' or normalize-space()='clear']"
    )
    FLIGHT_NUMBERS = "p[mattooltip='Flight Arrival Departure Numbers']"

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

    # ==================== SEARCH HELPERS ====================
    def get_flight_count(self) -> int:
        """Returns the current count of visible departed flight cards."""
        return self.page.locator(self.FLIGHT_ROW_CARDS).count()

    def extract_sample_search_terms(self) -> dict:
        """Extracts arrival and departure flight numbers from the first departed flight card."""
        cards = self.page.locator(self.FLIGHT_ROW_CARDS)
        if cards.count() == 0:
            return {}

        first_card = cards.first
        terms = {
            "raw_flight_numbers": "",
            "arrival_flight": "",
            "departure_flight": "",
        }

        fn_loc = first_card.locator(self.FLIGHT_NUMBERS)
        if fn_loc.count() > 0 and fn_loc.first.is_visible():
            raw_fn = fn_loc.first.inner_text().strip()
            terms["raw_flight_numbers"] = raw_fn
            parts = [p.strip() for p in raw_fn.split("-") if p.strip() and p.strip() != "-"]
            if len(parts) >= 1:
                terms["arrival_flight"] = parts[0]
            if len(parts) >= 2:
                terms["departure_flight"] = parts[1]

        logger.info(f"Extracted sample departed search terms: {terms}")
        return terms

    @allure.step("Search Departed Flight with query: {query}")
    def search_flight(self, query: str):
        """Enters a search query into the flight search input and triggers search."""
        search_input = self.page.locator(self.SEARCH_INPUT).first
        expect(search_input).to_be_visible(timeout=15000)

        search_input.click()
        search_input.fill(query)
        self.page.wait_for_timeout(400)

        search_btn = self.page.locator(self.SEARCH_BUTTON)
        if search_btn.count() > 0 and search_btn.first.is_visible():
            search_btn.first.click()
        else:
            search_input.press("Enter")

        self.page.wait_for_timeout(1500)
        self.wait_for_loading_to_finish()
        logger.info(f"Executed flight search for query: '{query}'")

    @allure.step("Clear Flight Search")
    def clear_search(self):
        """Clears the search input and restores the unfiltered departed flight list."""
        clear_icon = self.page.locator(self.SEARCH_CLEAR_ICON)
        search_input = self.page.locator(self.SEARCH_INPUT).first
        expect(search_input).to_be_visible(timeout=15000)

        if clear_icon.count() > 0 and clear_icon.first.is_visible():
            clear_icon.first.click()
            self.page.wait_for_timeout(500)
        else:
            search_input.click()
            search_input.fill("")
            self.page.wait_for_timeout(400)

            search_btn = self.page.locator(self.SEARCH_BUTTON)
            if search_btn.count() > 0 and search_btn.first.is_visible():
                search_btn.first.click()
            else:
                search_input.press("Enter")

        self.page.wait_for_timeout(1500)
        self.wait_for_loading_to_finish()
        logger.info("Cleared flight search input")

    def verify_matching_results(self, query: str) -> int:
        """Asserts at least one matching flight card is visible and contains the query."""
        cards = self.page.locator(self.FLIGHT_ROW_CARDS)
        count = cards.count()
        assert count > 0, f"Expected matching departed flight cards for query '{query}', but found 0"

        query_compact = re.sub(r"\s+", "", query).lower()
        matched_count = 0

        for i in range(count):
            card = cards.nth(i)
            expect(card).to_be_visible(timeout=10000)
            card_text = card.inner_text()
            card_compact = re.sub(r"\s+", "", card_text).lower()
            if query_compact in card_compact:
                matched_count += 1

        assert matched_count > 0, (
            f"Found {count} card(s) after searching '{query}', but none contained '{query}'"
        )
        logger.info(f"Verified {matched_count}/{count} displayed card(s) match query '{query}'")
        return count

    def verify_no_results(self, invalid_query: str):
        """Asserts that an invalid flight search shows 0 cards or 'No Flights Available'."""
        cards = self.page.locator(self.FLIGHT_ROW_CARDS)
        no_flights = self.page.locator(self.NO_FLIGHTS_AVAILABLE)

        card_count = cards.count()
        has_empty_msg = no_flights.count() > 0 and no_flights.first.is_visible()

        assert card_count == 0 or has_empty_msg, (
            f"Expected no results for invalid search '{invalid_query}', "
            f"but found {card_count} card(s) and empty message visible={has_empty_msg}"
        )
        logger.info(
            f"Verified invalid search '{invalid_query}' returned no results "
            f"(cards={card_count}, empty_msg={has_empty_msg})"
        )

    # ==================== MAIN SEARCH WORKFLOW ====================
    @allure.step("Validate Flight Search Workflow in Departed Section")
    def validate_departed_flight_search(self) -> dict:
        """
        Executes end-to-end flight search validation in the Departed section:
        1. Captures initial departed flight count and sample flight numbers.
        2. Searches by arrival/primary flight number and verifies matching results.
        3. If a distinct departure flight number exists, searches by it and verifies results.
        4. Searches an invalid flight number and verifies empty/zero-card state.
        5. Clears search and verifies departed flights list is restored.
        """
        self.wait_for_loading_to_finish()
        initial_count = self.get_flight_count()
        no_flights = self.page.locator(self.NO_FLIGHTS_AVAILABLE)

        if initial_count == 0:
            if no_flights.count() > 0 and no_flights.first.is_visible():
                logger.info("Departed tab shows 'No Flights Available'. Skipping flight-specific search.")
            else:
                logger.warning("No departed flight cards found to run search validation.")
            return {"initial_count": 0, "skipped": True}

        terms = self.extract_sample_search_terms()
        primary_query = terms.get("arrival_flight") or terms.get("departure_flight")
        if not primary_query:
            pytest.fail("Could not extract a sample flight number from the first departed flight card")

        # 1. Positive search with primary (arrival) flight number
        self.search_flight(primary_query)
        primary_result_count = self.verify_matching_results(primary_query)
        self.attach_screenshot("departed_search_primary_match")

        # 2. Positive search with departure flight number (if distinct)
        departure_query = terms.get("departure_flight")
        departure_result_count = None
        if departure_query and departure_query != primary_query:
            self.clear_search()
            self.search_flight(departure_query)
            departure_result_count = self.verify_matching_results(departure_query)
            self.attach_screenshot("departed_search_departure_match")

        # 3. Negative search with non-existent flight number
        invalid_query = "ZZZ99999"
        self.clear_search()
        self.search_flight(invalid_query)
        self.verify_no_results(invalid_query)
        self.attach_screenshot("departed_search_no_results")

        # 4. Clear search and verify list restoration
        self.clear_search()
        restored_count = self.get_flight_count()
        assert restored_count > 0, "Departed flight list did not restore after clearing search"
        self.attach_screenshot("departed_search_restored")

        summary = {
            "initial_count": initial_count,
            "primary_query": primary_query,
            "primary_result_count": primary_result_count,
            "departure_query": departure_query,
            "departure_result_count": departure_result_count,
            "invalid_query": invalid_query,
            "restored_count": restored_count,
            "skipped": False,
        }
        logger.info(f"Departed Flight Search validation summary: {summary}")
        return summary
