from flask import Flask, request, jsonify
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time

app = Flask(__name__)

# Configure Chrome options
chrome_options = Options()
# chrome_options.add_argument("--headless")  # Enable headless mode
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-infobars")
chrome_options.add_argument("--disable-extensions")
chrome_options.add_argument("--disable-notifications")
chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
chrome_options.add_argument("--disable-features=NetworkService")
chrome_options.add_argument("--dns-prefetch-disable")
chrome_options.add_argument("--start-maximized")

# Global WebDriver instance
driver = webdriver.Chrome(options=chrome_options)

# def initialize_driver():
#     """Initialize the driver by loading the homepage"""
#     try:
#         driver.get("https://www.getyourguide.com/")
#         WebDriverWait(driver, 15).until(
#             EC.presence_of_element_located((By.CSS_SELECTOR, "input.search-box-field"))
#         )
#         return True
#     except Exception as e:
#         print(f"Failed to initialize driver: {str(e)}")
#         return False

# Method to scrape activities for a given country
def scrape_activities_for_country(country):
    result = []
    try:
        # Check if we're on the homepage, if not navigate there
        driver.get("https://www.getyourguide.com/")
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input.search-box-field"))
        )

        # Wait for search box and interact
        input_field = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.search-box-field"))
        )

        # Clear and input new value
        input_field.clear()
        input_field.send_keys(country)

        # Find and click the search button
        search_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.search-bar__submit-btn"))
        )
        search_button.click()

        # Wait for results to load
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".grid-wrapper.container"))
        )

        # Add scrolling to load all content
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)  # Allow time for content to load after scroll
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        # Scrape activity cards
        activities = driver.find_elements(By.CSS_SELECTOR, ".activity-card-block")

        # Process each activity card
        for activity in activities:
            try:
                title_element = activity.find_element(By.CSS_SELECTOR, "h3.vertical-activity-card__title")
                title = title_element.text.strip()

                rating = "N/A"
                reviews = "N/A"
                try:
                    rating_element = activity.find_element(By.CSS_SELECTOR, ".c-activity-rating__rating")
                    rating = rating_element.text.strip()
                    reviews_element = activity.find_element(By.CSS_SELECTOR, ".c-activity-rating__label")
                    reviews = reviews_element.text.strip().replace('(', '').replace(')', '')
                except:
                    pass

                duration = "N/A"
                try:
                    duration_element = activity.find_element(By.CSS_SELECTOR, ".activity-attributes__attribute")
                    duration = duration_element.text.split('•')[0].strip()
                except:
                    pass

                price = "N/A"
                try:
                    price_element = activity.find_element(By.CSS_SELECTOR, "ins.activity-price__text span.activity-price__text-price")
                    price = price_element.text.strip()
                except:
                    pass

                if price == "N/A":
                    try:
                        fallback_price_element = activity.find_element(By.CSS_SELECTOR, "span.c-text-atom--body-compact-strong.activity-price__text-price")
                        price = fallback_price_element.text.strip()
                    except:
                        pass

                image_url = "N/A"
                try:
                    image_element = activity.find_element(By.CSS_SELECTOR, "img.c-image__img")
                    image_url = image_element.get_attribute("src")
                except:
                    pass

                result.append({
                    "title": title,
                    "rating": rating,
                    "reviews": reviews,
                    "duration": duration,
                    "price": price,
                    "image_url": image_url
                })

            except Exception as e:
                print(f"Error processing activity: {str(e)}")
                continue

        # Return to homepage for next search
        driver.get("https://www.getyourguide.com/")
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input.search-box-field"))
        )

    except Exception as e:
        print(f"Error occurred for {country}: {str(e)}")
        # Try to recover by going back to homepage
        driver.get("https://www.getyourguide.com/")
        time.sleep(2)

    return result

# Define the Flask route to scrape activities for a country
@app.route('/scrape', methods=['POST'])
def scrape():
    data = request.get_json()
    country = data.get('country')

    if not country:
        return jsonify({"error": "Country is required"}), 400

    activities = scrape_activities_for_country(country)

    if activities:
        return jsonify({"country": country, "activities": activities}), 200
    else:
        return jsonify({"message": "No activities found or an error occurred"}), 404

@app.teardown_appcontext
def shutdown_driver(exception=None):
    """Ensure the driver is properly closed when the app shuts down"""
    if driver:
        driver.quit()

if __name__ == '__main__':
    app.run(debug=True)

    # Initialize the driver before starting the app
    # if initialize_driver():
    #     app.run(debug=True)
    # else:
    #     print("Failed to initialize WebDriver. Exiting...")