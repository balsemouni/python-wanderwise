from webdriver_manager.chrome import ChromeDriverManager
from selenium import webdriver

# This will only download/install the ChromeDriver if it's not cached or the version is outdated
driver = webdriver.Chrome(ChromeDriverManager().install())
