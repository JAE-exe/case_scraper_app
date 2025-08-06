import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from selenium.webdriver.support.ui import Select

def get_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service(executable_path=r"C:\\chromedriver-win64\\chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def scrape_case_data(case_type, case_number, year):
    driver = get_driver()
    driver.get("https://delhihighcourt.nic.in/app/get-case-type-status")

    wait = WebDriverWait(driver, 10)

    try:
        # Select case type
        dropdown = wait.until(EC.presence_of_element_located((By.ID, "case_type")))
        select = Select(dropdown)
        select.select_by_visible_text(case_type)

        # Fill in number & year
        driver.find_element(By.NAME, "case_number").send_keys(case_number)
        driver.find_element(By.NAME, "year").send_keys(year)

        # Auto-fill CAPTCHA
        captcha_text = wait.until(EC.presence_of_element_located((By.ID, "captcha-code"))).text.strip()
        print("Fetched CAPTCHA:", captcha_text)
        captcha_input = driver.find_element(By.ID, "captchaInput")
        captcha_input.clear()
        captcha_input.send_keys(captcha_text)

        # Submit
        driver.find_element(By.ID, "search").click()
        print("Form submitted")

        # Wait for results on same page
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "tbody tr")))
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # Extract row
        table_row = soup.select_one("tbody tr")
        if not table_row:
            raise Exception("No results found.")

        cols = table_row.find_all("td")
        case_details = cols[1].text.strip()
        petitioner_respondent_html = cols[2].decode_contents().split("<br>VS.")
        petitioner = BeautifulSoup(petitioner_respondent_html[0], "html.parser").text.strip()
        respondent = BeautifulSoup(petitioner_respondent_html[1], "html.parser").text.strip() if len(petitioner_respondent_html) > 1 else "NA"

        court_info = cols[3].text.strip()
        hearing_date = "NA"
        for line in court_info.split("\n"):
            if "Last Date" in line:
                hearing_date = line.split(":")[-1].strip()
            elif "Next Date" in line and line.split(":")[-1].strip() != "NA":
                hearing_date = line.split(":")[-1].strip()

        # Extract Orders link
        order_link = cols[1].find_all("a")[-1].get("href")

    except Exception as e:
        driver.quit()
        raise Exception("Error scraping summary: " + str(e))

    # Scrape orders
    orders = []
    try:
        driver.get(order_link)
        time.sleep(2)
        orders_soup = BeautifulSoup(driver.page_source, "html.parser")
        rows = orders_soup.select("tbody tr")
        for row in rows:
            tds = row.find_all("td")
            if len(tds) >= 3:
                pdf_url = tds[1].find("a")["href"]
                date = tds[2].text.strip()
                orders.append({"date": date, "pdf_url": pdf_url})
    except Exception as e:
        print("Warning: Order scraping failed:", e)

    driver.quit()

    return {
        "case_number": f"{case_type} {case_number}/{year}",
        "petitioner": petitioner,
        "respondent": respondent,
        "hearing_date": hearing_date,
        "status": "DISPOSED",
        "orders": orders
    }
