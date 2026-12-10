import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

@pytest.fixture
def driver():
    o = UiAutomator2Options()
    o.platform_name = "Android"
    o.app_package = "com.android.settings"
    o.app_activity = ".Settings"
    d = webdriver.Remote("http://127.0.0.1:4723", options=o)
    d.implicitly_wait(10)
    yield d
    d.quit()

def test_settings_opens(driver):
    assert driver.current_package == "com.android.settings"
    driver.save_screenshot("settings_home.png")

def test_search_exists(driver):
    els = driver.find_elements(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Search")')
    assert len(els) > 0
