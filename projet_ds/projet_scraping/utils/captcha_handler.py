# utils/captcha_handler.py
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import pyautogui
import time

def handle_captcha(url):
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=chrome_options)
    
    print(f"\nCAPTCHA detected! Please solve it in the browser window...")
    driver.get(url)
    
    # Wait for the user to solve the CAPTCHA
    input("Press Enter in the console after solving the CAPTCHA...")
    time.sleep(2)

    # Simulate pressing Enter key
    pyautogui.press('enter')
    
    # Wait for a few seconds to ensure the CAPTCHA is solved
    time.sleep(5)
    
    cookies = driver.get_cookies()
    driver.quit()
    return cookies