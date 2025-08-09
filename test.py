from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

# Initialize the WebDriver (Chrome example)
driver = webdriver.Chrome()
driver.get("https://www.booking.com")  # Replace with your URL

# Step 1: Open the calendar (if needed)
try:
    calendar_trigger = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "ed9f289288"))
    )
    calendar_trigger.click()
except Exception as e:
    print(f"Error opening calendar: {e}")

# Step 2: Wait for the calendar to load
try:
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "tbody td[role='gridcell']"))
    )
except Exception as e:
    print(f"Calendar not loaded: {e}")

# Step 3: Select August 4th (Check-in)
try:
    august_4 = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "span[data-date='2025-08-04']"))
    )
    august_4.click()
    print("Selected August 4 (Check-in)")
except Exception as e:
    print(f"Error selecting August 4: {e}")

# Step 4: Select August 5th (Check-out)
try:
    august_5 = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "span[data-date='2025-08-05']"))
    )
    august_5.click()
    print("Selected August 5 (Check-out)")
except Exception as e:
    print(f"Error selecting August 5: {e}")

# Optional: Close the calendar (if needed)
try:
    close_button = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Close calendar']")
    close_button.click()
except:
    pass  # Ignore if no close button exists

# Continue with your automation...