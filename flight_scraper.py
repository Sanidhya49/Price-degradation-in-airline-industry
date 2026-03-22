import time
import pandas as pd
from datetime import datetime
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
# CONFIGURATION - UPDATE THESE FOR YOUR RUN
# ==========================================

# Example URL for Delhi (DEL) to Bengaluru (BLR) flight search.
# Note: Update the date in the URL if it has passed. Format is DD/MM/YYYY.
TARGET_URL = "https://www.makemytrip.com/flight/search?itinerary=DEL-BLR-25/12/2024&tripType=O&paxType=A-1_C-0_I-0&intl=false&cabinClass=E"

# ---------------------------------------------------------
# EXTREMELY IMPORTANT: UPDATE THESE HTML CLASSES (SEE GUIDE)
# ---------------------------------------------------------
# You need to Inspect the webpage (Right Click > Inspect) to find the exact class names.
# Websites change these frequently to prevent scraping.
# Replace the strings below with the actual class names you find.

FLIGHT_CARD_CLASS = "INSERT_FLIGHT_CARD_CLASS_HERE"  # e.g., "makeFlex spaceBetween" or similar container for one flight
AIRLINE_NAME_CLASS = "INSERT_AIRLINE_NAME_CLASS_HERE"  # e.g., "airlineName"
DEPARTURE_TIME_CLASS = "INSERT_DEPARTURE_TIME_CLASS_HERE"  # e.g., "appendRight8"
PRICE_CLASS = "INSERT_PRICE_CLASS_HERE"  # e.g., "blackText fontSize18 blackFont"

def parse_price(price_str):
    """
    Cleans the extracted price string to keep only numeric values.
    Example: "₹ 5,342" -> "5342"
    """
    if not price_str:
        return None
    # Keep only digits
    cleaned = ''.join(char for char in price_str if char.isdigit())
    return int(cleaned) if cleaned else None

def scrape_flights():
    print("🚀 Initializing undetected-chromedriver...")
    
    # Setup Chrome options
    options = uc.ChromeOptions()
    # Running headless might trigger bot detection on travel sites more easily,
    # but let's try opening normally in background or headless based on preference.
    # options.add_argument('--headless') # Uncomment if you want invisible browser
    
    # Initialize the browser
    driver = uc.Chrome(options=options)
    
    extracted_data = []

    try:
        print(f"🌐 Navigating to URL: {TARGET_URL}")
        driver.get(TARGET_URL)

        # -------------------------------------------------------------
        # WAIT FOR DYNAMIC ELEMENTS TO LOAD
        # -------------------------------------------------------------
        print("⏳ Waiting for the page to render and JavaScript to execute...")
        
        # We explicitly wait until at least one flight card element is present on the screen.
        # It waits up to 30 seconds before failing.
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CLASS_NAME, FLIGHT_CARD_CLASS.split()[0] if " " in FLIGHT_CARD_CLASS else FLIGHT_CARD_CLASS))
        )
        
        # Add a hard sleep just to ensure all dynamic chunks (like prices) settled heavily
        time.sleep(5)
        
        print("✅ Page loaded successfully! Parsing content...")

        # Get the fully rendered source code
        page_source = driver.page_source
        
        # Pass the HTML to BeautifulSoup for parsing
        soup = BeautifulSoup(page_source, "html.parser")
        
        # Find all individual flight cards on the page
        flight_cards = soup.find_all("div", class_=FLIGHT_CARD_CLASS)
        print(f"✈️ Found {len(flight_cards)} flight listings. Extracting details...")
        
        for card in flight_cards:
            # 1. Extract Airline Name
            airline_elem = card.find(class_=AIRLINE_NAME_CLASS)
            airline = airline_elem.text.strip() if airline_elem else "Unknown"
            
            # 2. Extract Departure Time
            dept_elem = card.find(class_=DEPARTURE_TIME_CLASS)
            departure_time = dept_elem.text.strip() if dept_elem else "Unknown"
            
            # 3. Extract Price
            price_elem = card.find(class_=PRICE_CLASS)
            price_text = price_elem.text.strip() if price_elem else "0"
            price_inr = parse_price(price_text)
            
            # Append compiled data
            extracted_data.append({
                "Date_Extracted": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Route": "DEL-BLR",
                "Airline": airline,
                "Departure_Time": departure_time,
                "Scraped_Price_INR": price_inr
            })

    except Exception as e:
        print(f"❌ An error occurred during scraping: {e}")
        print("Make sure you have updated the HTML class names at the top of the script!")
    
    finally:
        print("🛑 Closing browser...")
        driver.quit()

    # ==========================================
    # DATA EXPORT
    # ==========================================
    if extracted_data:
        # Structure data with Pandas
        df = pd.DataFrame(extracted_data)
        
        # 1. Export to CSV
        csv_filename = "Flight_Pricing_Methodology_Proof.csv"
        df.to_csv(csv_filename, index=False)
        print(f"📦 Successfully saved data to CSV: {csv_filename}")
        
        # 2. Export to Excel format as requested
        excel_filename = "Flight_Pricing_Methodology_Proof.xlsx"
        df.to_excel(excel_filename, index=False)
        print(f"📊 Successfully saved data to Excel: {excel_filename}")
        
        print(df.head()) # Previewing the data in terminal
    else:
        print("⚠️ No data was extracted. Please check the website layout and your HTML classes.")

if __name__ == "__main__":
    scrape_flights()
