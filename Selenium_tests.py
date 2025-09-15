import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Фикстура для браузера (Chrome)
@pytest.fixture
def browser():
    driver = webdriver.Chrome()  
    driver.implicitly_wait(10)
    yield driver
    driver.quit()

# Тест логина в веб-приложение
def test_login_ui(browser):
    browser.get("https://example.com/login/")
    username_field = browser.find_element(By.ID, "username")
    password_field = browser.find_element(By.ID, "password")
    submit_button = browser.find_element(By.ID, "submit")

    username_field.send_keys("testuser")
    password_field.send_keys("TestPass123!")
    submit_button.click()

    wait = WebDriverWait(browser, 10)
    dashboard = wait.until(EC.presence_of_element_located((By.ID, "dashboard")))
    assert "Welcome, testuser" in dashboard.text

# Тест формы создания продукта
def test_create_product_ui(browser):
    browser.get("https://example.com/products/create/")
    name_field = browser.find_element(By.ID, "name")
    price_field = browser.find_element(By.ID, "price")
    submit_button = browser.find_element(By.ID, "submit")

    name_field.send_keys("New Product")
    price_field.send_keys("150")
    submit_button.click()

    wait = WebDriverWait(browser, 10)
    success_message = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "success")))
    assert "Product created successfully" in success_message.text

# Тест ошибки валидации формы
def test_create_product_fail_ui(browser):
    browser.get("https://example.com/products/create/")
    name_field = browser.find_element(By.ID, "name")
    price_field = browser.find_element(By.ID, "price")
    submit_button = browser.find_element(By.ID, "submit")

    name_field.send_keys("") 
    price_field.send_keys("-10")  
    submit_button.click()

    wait = WebDriverWait(browser, 10)
    error_message = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "error")))
    assert "Name is required" in error_message.text
    assert "Price cannot be negative" in error_message.text

# Тест навигации и проверки элементов страницы
def test_navigation_ui(browser):
    browser.get("https://example.com/")
    link = browser.find_element(By.LINK_TEXT, "Products")
    link.click()

    wait = WebDriverWait(browser, 10)
    table = wait.until(EC.presence_of_element_located((By.ID, "product-table")))
    assert table.is_displayed()
    rows = table.find_elements(By.TAG_NAME, "tr")
    assert len(rows) > 1  
