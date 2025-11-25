import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from typing import Dict, List, Optional
from config_manager import ConfigManager
from excel_processor import ExcelProcessor


class AsFamAutomation:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.driver = None
        self.wait = None
        self.current_user = None
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('asfam_automation.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        # Set Swiss locale environment variables
        import os as os_module
        os_module.environ['LANG'] = 'de_CH.UTF-8'
        os_module.environ['LANGUAGE'] = 'de_CH:de:en'
        os_module.environ['LC_ALL'] = 'de_CH.UTF-8'

        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Run in headless mode (no GUI)
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")

        # Comprehensive Swiss German locale settings
        chrome_options.add_argument("--lang=de-CH")
        chrome_options.add_argument("--accept-lang=de-CH,de;q=0.9,en;q=0.8")

        # Set Swiss preferences
        chrome_options.add_experimental_option('prefs', {
            'intl.accept_languages': 'de-CH,de,en',
            'intl.charset_default': 'UTF-8',
            'profile.default_content_setting_values.geolocation': 1,
            'profile.managed_default_content_settings.geolocation': 1
        })

        # Use Google Chrome (snap Chromium has sandboxing issues with Selenium)
        chrome_options.binary_location = "/opt/google/chrome/chrome"

        # Use our downloaded ChromeDriver that matches Chrome version
        import os
        chromedriver_path = os.path.join(os.path.dirname(__file__), "chromedriver")
        service = Service(executable_path=chromedriver_path)

        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        self.wait = WebDriverWait(self.driver, 10)
        self.logger.info("WebDriver setup complete")
    
    def login(self, username: str, password: str) -> bool:
        """Login to the AsFam website"""
        try:
            url = self.config.get_website_url()
            print(f"🌐 Navigating to: {url}")
            self.logger.info(f"Navigating to {url}")
            self.driver.get(url)
            
            print("⏳ Waiting for login form to load...")
            # Wait for login form to load using the specific XPath
            self.wait.until(EC.presence_of_element_located((By.XPATH, "/html/body/section/form/div/fieldset[1]/ol/li[1]/input")))
            
            print("🔑 Entering username...")
            # Find and fill username field using the exact XPath
            username_field = self.driver.find_element(By.XPATH, "/html/body/section/form/div/fieldset[1]/ol/li[1]/input")
            username_field.clear()
            username_field.send_keys(username)
            
            print("🔒 Entering password...")
            # Find and fill password field using the exact XPath
            password_field = self.driver.find_element(By.XPATH, "/html/body/section/form/div/fieldset[1]/ol/li[2]/input")
            password_field.clear()
            password_field.send_keys(password)
            
            print("🖱️ Clicking login button...")
            # Find and click login button - try different selectors
            login_button_selectors = [
                "//button[@type='submit']",
                "//input[@type='submit']",
                "//button[contains(text(), 'Login')]",
                "//input[contains(@value, 'Login')]"
            ]
            
            for selector in login_button_selectors:
                try:
                    login_button = self.driver.find_element(By.XPATH, selector)
                    login_button.click()
                    print(f"✅ Clicked login button using: {selector}")
                    break
                except NoSuchElementException:
                    continue
            
            print("⏳ Waiting for login to complete...")
            # Wait for login to complete (check for dashboard or main page)
            time.sleep(3)
            
            # Check if login was successful
            if "login" in self.driver.current_url.lower():
                print("❌ Login failed - still on login page")
                self.logger.error("Login failed - still on login page")
                return False
            
            self.current_user = username
            print(f"✅ Successfully logged in as {username}")
            self.logger.info(f"Successfully logged in as {username}")
            return True
            
        except Exception as e:
            print(f"❌ Login failed: {e}")
            self.logger.error(f"Login failed: {e}")
            return False
    
    def logout(self):
        """Logout from current session"""
        try:
            # Look for logout button/link
            logout_selectors = [
                "//a[contains(@href, 'logout')]",
                "//button[contains(text(), 'Logout')]",
                "//a[contains(text(), 'Logout')]"
            ]
            
            for selector in logout_selectors:
                try:
                    logout_element = self.driver.find_element(By.XPATH, selector)
                    logout_element.click()
                    self.logger.info("Logged out successfully")
                    self.current_user = None
                    return
                except NoSuchElementException:
                    continue
            
            self.logger.warning("Could not find logout button")
            
        except Exception as e:
            self.logger.error(f"Logout failed: {e}")
    
    def search_patient(self, patient_name: str, patient_number: str) -> bool:
        """Search for a patient by name in the client list"""
        try:
            print(f"🔍 Searching for patient: {patient_name} ({patient_number})")
            self.logger.info(f"Searching for patient: {patient_name} ({patient_number})")
            
            # Wait for the client list to load
            print("⏳ Waiting for client list to load...")
            time.sleep(3)
            
            # Look for the patient in the client list table
            # The client list contains links like: <a href="https://asfam.verua.ch/start.php?id_k=1000&sicht=2&aktiv=1"><strong>LUCANIK, Damian</strong> (30.08.2018)</a>
            
            # Try different strategies to find the patient
            patient_selectors = [
                f"//a[contains(., '{patient_name}')]",
                f"//strong[contains(., '{patient_name}')]",
                f"//*[contains(text(), '{patient_name}')]",
                f"//*[contains(text(), '{patient_number}')]"
            ]
            
            patient_element = None
            for selector in patient_selectors:
                try:
                    patient_element = self.driver.find_element(By.XPATH, selector)
                    print(f"✅ Found patient element: {patient_name}")
                    break
                except NoSuchElementException:
                    continue
            
            if not patient_element:
                print(f"❌ Could not find patient in client list: {patient_name}")
                self.logger.error(f"Could not find patient in client list: {patient_name}")
                return False
            
            # If we found a strong element, get the parent link
            if patient_element.tag_name == "strong":
                try:
                    patient_link = patient_element.find_element(By.XPATH, "./..")
                    if patient_link.tag_name == "a":
                        patient_element = patient_link
                except NoSuchElementException:
                    pass
            
            print(f"🖱️ Clicking on patient: {patient_name}")
            patient_element.click()
            self.logger.info(f"Found and selected patient: {patient_name}")
            
            # Wait for the patient page to load
            print("⏳ Waiting for patient page to load...")
            time.sleep(3)
            
            return True
            
        except Exception as e:
            print(f"❌ Patient search failed: {e}")
            self.logger.error(f"Patient search failed: {e}")
            return False
    
    def navigate_to_monthly_data_entry(self) -> bool:
        """Navigate to the monthly data entry section"""
        try:
            print("📊 Navigating to monthly data entry...")
            self.logger.info("Navigating to monthly data entry")
            
            # Wait for the iframe to load
            print("⏳ Waiting for iframe to load...")
            time.sleep(3)
            
            # Switch to the iframe that contains the client data
            iframe_selectors = [
                "//iframe[@name='edit_data']",
                "//iframe[@id='framefenster']",
                "//iframe[contains(@src, 'index_klient')]"
            ]
            
            iframe_element = None
            for selector in iframe_selectors:
                try:
                    iframe_element = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found iframe")
                    break
                except NoSuchElementException:
                    continue
            
            if not iframe_element:
                print("❌ Could not find iframe")
                self.logger.error("Could not find iframe")
                return False
            
            # Switch to the iframe
            print("🔄 Switching to iframe...")
            self.driver.switch_to.frame(iframe_element)
            
            # Look for the "Monats-Leistungserfassung" link in the iframe
            data_entry_selectors = [
                "//a[contains(text(), 'Monats-Leistungserfassung')]",
                "//a[contains(., 'Monats-Leistungserfassung')]",
                "//*[contains(text(), 'Monats-Leistungserfassung')]"
            ]
            
            data_entry_link = None
            for selector in data_entry_selectors:
                try:
                    data_entry_link = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found monthly data entry link")
                    break
                except NoSuchElementException:
                    continue
            
            if not data_entry_link:
                print("❌ Could not find monthly data entry link in iframe")
                self.logger.error("Could not find monthly data entry link in iframe")
                # Switch back to main content
                self.driver.switch_to.default_content()
                return False
            
            print("🖱️ Clicking on monthly data entry...")
            data_entry_link.click()
            self.logger.info("Clicked on monthly data entry")
            
            # Switch back to main content
            self.driver.switch_to.default_content()
            
            print("⏳ Waiting for data entry page to load...")
            # Wait for the page to load
            time.sleep(3)
            return True
            
        except Exception as e:
            print(f"❌ Navigation to monthly data entry failed: {e}")
            self.logger.error(f"Navigation to monthly data entry failed: {e}")
            # Make sure we switch back to main content in case of error
            try:
                self.driver.switch_to.default_content()
            except:
                pass
            return False
    
    def select_month(self, year: int, month: int) -> bool:
        """Select the appropriate month for data entry - works within iframe"""
        try:
            print(f"📅 Selecting month: {year}-{month:02d}")
            self.logger.info(f"Selecting month: {year}-{month:02d}")
            
            # Wait for the iframe to load
            print("⏳ Waiting for iframe to load...")
            time.sleep(3)
            
            # Switch to the iframe that contains the month selection
            iframe_selectors = [
                "//iframe[@name='edit_data']",
                "//iframe[@id='framefenster']",
                "//iframe[contains(@src, 'ml_erfassung')]"
            ]
            
            iframe_element = None
            for selector in iframe_selectors:
                try:
                    iframe_element = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found iframe for month selection")
                    break
                except NoSuchElementException:
                    continue
            
            if not iframe_element:
                print("❌ Could not find iframe for month selection")
                self.logger.error("Could not find iframe for month selection")
                return False
            
            # Switch to the iframe
            print("🔄 Switching to iframe for month selection...")
            self.driver.switch_to.frame(iframe_element)
            
            # Look for month selection dropdown or input within the iframe
            month_selectors = [
                "//select[contains(@name, 'v_monat')]",
                "//select[contains(@name, 'month')]",
                "//*[contains(text(), 'Für welchen Monat sollen Leistungen erfasst werden')]//following::select[1]"
            ]
            
            month_element = None
            for selector in month_selectors:
                try:
                    month_element = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found month selection element in iframe")
                    break
                except NoSuchElementException:
                    continue
            
            if not month_element:
                print("❌ Could not find month selection element in iframe")
                self.logger.error("Could not find month selection element in iframe")
                # Switch back to main content
                self.driver.switch_to.default_content()
                return False
            
            # Handle month selection using JavaScript directly
            if month_element.tag_name == "select":
                month_str = f"{month:02d}"
                print(f"🔍 Selecting month {month:02d} using JavaScript...")
                
                # Use JavaScript to directly set the value and trigger change
                script = f"""
                var select = arguments[0];
                var targetValue = '{month_str}';
                
                // Try to find and select the option
                for (var i = 0; i < select.options.length; i++) {{
                    var option = select.options[i];
                    if (option.value.includes(targetValue) || option.text.includes('{month}')) {{
                        select.value = option.value;
                        console.log('Selected month: ' + option.text);
                        break;
                    }}
                }}
                
                // Trigger change event
                var event = new Event('change', {{ bubbles: true }});
                select.dispatchEvent(event);
                """
                
                self.driver.execute_script(script, month_element)
                self.logger.info(f"Selected month: {month:02d}")
                
                # Wait for the selection to take effect
                time.sleep(2)
                
                # Switch back to main content
                self.driver.switch_to.default_content()
                return True
            
            print(f"❌ Could not select month {year}-{month:02d}")
            self.logger.error(f"Could not select month {year}-{month:02d}")
            # Switch back to main content
            self.driver.switch_to.default_content()
            return False
            
        except Exception as e:
            print(f"❌ Month selection failed: {e}")
            self.logger.error(f"Month selection failed: {e}")
            # Make sure we switch back to main content in case of error
            try:
                self.driver.switch_to.default_content()
            except:
                pass
            return False
    
    def apply_flexible_tariffs(self) -> bool:
        """Click the 'Auswahl Flexible Tarife übernehmen und zur Leistungserfassung' button"""
        try:
            print("💳 Applying flexible tariffs...")
            self.logger.info("Applying flexible tariffs")
            
            # Wait for the iframe to load
            print("⏳ Waiting for iframe to load...")
            time.sleep(3)
            
            # Switch to the iframe that contains the flexible tariffs form
            iframe_selectors = [
                "//iframe[@name='edit_data']",
                "//iframe[@id='framefenster']",
                "//iframe[contains(@src, 'ml_erfassung')]"
            ]
            
            iframe_element = None
            for selector in iframe_selectors:
                try:
                    iframe_element = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found iframe")
                    break
                except NoSuchElementException:
                    continue
            
            if not iframe_element:
                print("❌ Could not find iframe")
                self.logger.error("Could not find iframe")
                return False
            
            # Switch to the iframe
            print("🔄 Switching to iframe...")
            self.driver.switch_to.frame(iframe_element)
            
            # Look for the "Auswahl Flexible Tarife übernehmen und zur Leistungserfassung" button
            tariff_button_selectors = [
                "//input[@value='Auswahl Flexible Tarife übernehmen und zur Leistungserfassung']",
                "//input[contains(@value, 'Auswahl Flexible Tarife')]",
                "//input[@type='submit']"
            ]
            
            tariff_button = None
            for selector in tariff_button_selectors:
                try:
                    tariff_button = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found flexible tariffs button")
                    break
                except NoSuchElementException:
                    continue
            
            if not tariff_button:
                print("❌ Could not find flexible tariffs button in iframe")
                self.logger.error("Could not find flexible tariffs button in iframe")
                # Switch back to main content
                self.driver.switch_to.default_content()
                return False
            
            print("🖱️ Clicking flexible tariffs button...")
            tariff_button.click()
            self.logger.info("Clicked flexible tariffs button")
            
            # Switch back to main content
            self.driver.switch_to.default_content()
            
            print("⏳ Waiting for tariff selection to complete...")
            # Wait for the next page to load
            time.sleep(3)
            return True
            
        except Exception as e:
            print(f"❌ Applying flexible tariffs failed: {e}")
            self.logger.error(f"Applying flexible tariffs failed: {e}")
            # Make sure we switch back to main content in case of error
            try:
                self.driver.switch_to.default_content()
            except:
                pass
            return False
    
    
    def enter_daily_data(self, patient_data: Dict, year: int, month: int) -> bool:
        """Enter daily data for a patient - for tariffs B/C"""
        try:
            print("📝 Entering daily data for patient...")
            self.logger.info("Entering daily data for patient")
            
            # Wait for the data entry form to load
            print("⏳ Waiting for data entry form to load...")
            time.sleep(3)
            
            # Switch to the iframe that contains the data entry form
            iframe_selectors = [
                "//iframe[@name='edit_data']",
                "//iframe[@id='framefenster']",
                "//iframe[contains(@src, 'ml_erfassung')]"
            ]
            
            iframe_element = None
            for selector in iframe_selectors:
                try:
                    iframe_element = self.driver.find_element(By.XPATH, selector)
                    print("✅ Found iframe for data entry")
                    break
                except NoSuchElementException:
                    continue
            
            if not iframe_element:
                print("❌ Could not find iframe for data entry")
                self.logger.error("Could not find iframe for data entry")
                return False
            
            # Switch to the iframe
            print("🔄 Switching to iframe for data entry...")
            self.driver.switch_to.frame(iframe_element)
            
            # Get the patient's data from Excel
            patient_name = patient_data['name']
            patient_number = patient_data['patient_number']
            tariff = patient_data['tariff']
            
            print(f"📊 Processing patient: {patient_name} (Tariff: {tariff})")
            
            # Check if patient has both B and C tariffs
            has_tariff_c = 'tariff_c' in patient_data and 'tariff_c_data' in patient_data
            
            # Tariff field mapping
            tariff_field_mapping = {
                'a': 'dauer_51',
                'b': 'dauer_52', 
                'c': 'dauer_53'
            }
            tariff_field = tariff_field_mapping.get(tariff.lower())
            tariff_c_field = tariff_field_mapping.get('c') if has_tariff_c else None
            
            # Determine the maximum day with data for this patient
            max_day = 0
            for key in patient_data.keys():
                if key.startswith('day_'):
                    day_num = int(key.split('_')[1])
                    if patient_data[key] is not None and patient_data[key] > 0:
                        max_day = max(max_day, day_num)
            
            # Also check tariff_c_data if it exists
            if has_tariff_c:
                for key in patient_data['tariff_c_data'].keys():
                    if key.startswith('day_'):
                        day_num = int(key.split('_')[1])
                        if patient_data['tariff_c_data'][key] is not None and patient_data['tariff_c_data'][key] > 0:
                            max_day = max(max_day, day_num)
            
            print(f"📊 Maximum day with data: {max_day}")
            
            # Process days in batches: first 1-20, then 21-max_day
            # CRITICAL: After saving first 20, the form reuses line_1 through line_20 for the next batch
            batches = [(1, 20)]
            if max_day > 20:
                batches.append((21, max_day))
            
            for batch_num, (batch_start, batch_end) in enumerate(batches, 1):
                print(f"📦 Processing batch {batch_num}: days {batch_start}-{batch_end}")
                
                # Calculate the row number for the form
                # Batch 1 (days 1-20): use rows 1-20
                # Batch 2 (days 21-29): use rows 1-9 (form reuses numbering)
                row_offset = 0 if batch_num == 1 else 20
                
                # Process days in current batch
                for day in range(batch_start, batch_end + 1):
                    # Calculate the actual row number in the form
                    row_num = day - row_offset
                    day_str = f"{day:02d}"
                    
                    # Check if this day has data in Excel (for main tariff)
                    day_data = patient_data.get(f'day_{day}', None)
                    
                    # Check if this day has C tariff data (for patients with both B and C)
                    day_data_c = None
                    if has_tariff_c:
                        day_data_c = patient_data['tariff_c_data'].get(f'day_{day}', None)
                    
                    # Only process if there's data for either tariff
                    if (day_data is not None and day_data > 0) or (day_data_c is not None and day_data_c > 0):
                        print(f"📅 Day {day_str} (row {row_num}): entering B={day_data if day_data else 0}, C={day_data_c if day_data_c else 0}")
                        
                        # Generate random time between 08:00 and 17:00
                        import random
                        hour = random.randint(8, 16)
                        minute = random.randint(0, 59)
                        time_str = f"{hour:02d}:{minute:02d}"
                        
                        # Enter day number
                        try:
                            day_input = self.driver.find_element(By.XPATH, f"//input[@name='line_{row_num}[day]']")
                            day_input.clear()
                            day_input.send_keys(day_str)
                            print(f"  ✅ Entered day: {day_str}")
                        except NoSuchElementException:
                            print(f"  ❌ Could not find day input for row {row_num}")
                        
                        # Enter time
                        try:
                            time_input = self.driver.find_element(By.XPATH, f"//input[@name='line_{row_num}[time]']")
                            time_input.clear()
                            time_input.send_keys(time_str)
                            print(f"  ✅ Entered time: {time_str}")
                        except NoSuchElementException:
                            print(f"  ❌ Could not find time input for row {row_num}")
                        
                        # Enter value for the main tariff (B or C)
                        if tariff_field and day_data is not None and day_data > 0:
                            try:
                                value_input = self.driver.find_element(By.XPATH, f"//input[@name='line_{row_num}[{tariff_field}]']")
                                value_input.clear()
                                value_input.send_keys(str(int(day_data)))
                                print(f"  ✅ Entered {tariff.upper()} value: {int(day_data)}")
                            except NoSuchElementException:
                                print(f"  ❌ Could not find value input for {tariff.upper()}")
                        
                        # If patient has both B and C, enter C tariff data on the same line
                        if has_tariff_c and tariff_c_field and day_data_c is not None and day_data_c > 0:
                            try:
                                value_input_c = self.driver.find_element(By.XPATH, f"//input[@name='line_{row_num}[{tariff_c_field}]']")
                                value_input_c.clear()
                                value_input_c.send_keys(str(int(day_data_c)))
                                print(f"  ✅ Entered C value: {int(day_data_c)}")
                            except NoSuchElementException:
                                print(f"  ❌ Could not find value input for C")
                        
                        time.sleep(0.3)
                    else:
                        print(f"📅 Day {day_str}: no data")
                
                print(f"✅ Completed entering data for days {batch_start}-{batch_end}")
                
                # Save after each batch
                print(f"💾 Saving batch {batch_num}...")
                
                try:
                    # Look for "Einträge speichern" button
                    save_button_selectors = [
                        "//input[@value='Einträge speichern']",
                        "//input[contains(@value, 'speichern')]",
                        "//button[contains(text(), 'speichern')]"
                    ]
                    
                    save_button = None
                    for selector in save_button_selectors:
                        try:
                            save_button = self.driver.find_element(By.XPATH, selector)
                            print(f"✅ Found save button with selector: {selector}")
                            break
                        except NoSuchElementException:
                            continue
                    
                    if not save_button:
                        print("❌ Could not find 'Einträge speichern' button")
                        self.logger.error("Could not find save button")
                        break

                    print("🖱️ Clicking 'Einträge speichern' button...")
                    save_button.click()
                    self.logger.info(f"Clicked save button for batch {batch_num}")
                    print("✅ Clicked save button")
                    
                    # Wait for save to complete
                    print("⏳ Waiting for save to complete...")
                    time.sleep(5)
                    
                    # After first batch, wait for new rows to appear if there's more data
                    if batch_num == 1 and max_day > 20:
                        print("🔄 Waiting for new empty rows to appear after save...")
                        time.sleep(3)
                        print(f"✅ Ready to enter days 21-{max_day} in the new rows")
                        
                except Exception as e:
                    print(f"❌ Error during save: {e}")
                    self.logger.error(f"Error during save: {e}")
                    break
            
            # Switch back to main content
            self.driver.switch_to.default_content()
            
            return True
            
        except Exception as e:
            print(f"❌ Daily data entry failed: {e}")
            self.logger.error(f"Daily data entry failed: {e}")
            try:
                self.driver.switch_to.default_content()
            except:
                pass
            return False
    
    def process_patient_with_data_entry(self, patient_data: Dict, year: int, month: int) -> bool:
        """Process a single patient's data with full data entry for tariffs B/C"""
        try:
            self.logger.info(f"Processing patient with data entry: {patient_data['name']}")
            
            # Search for patient
            if not self.search_patient(patient_data['name'], patient_data['patient_number']):
                return False
            
            # Navigate to monthly data entry
            if not self.navigate_to_monthly_data_entry():
                return False
            
            # Select the correct month from Excel data
            if not self.select_month(year, month):
                return False
            
            # Apply flexible tariffs
            if not self.apply_flexible_tariffs():
                return False
            
            # Enter daily data for days 1-20
            if not self.enter_daily_data(patient_data, year, month):
                return False
            
            self.logger.info(f"Successfully processed patient with data entry: {patient_data['name']}")
            return True
            
        except Exception as e:
            self.logger.error(f"Patient processing with data entry failed: {e}")
            return False
    
    def process_tariff_group(self, patients: List[Dict], user_creds: Dict, year: int, month: int) -> int:
        """Process patients for a specific tariff group - all tariffs do full data entry"""
        try:
            self.logger.info(f"Processing patients for tariff group")
            
            # Login with appropriate user
            if not self.login(user_creds['username'], user_creds['password']):
                self.logger.error("Failed to login for tariff group")
                return 0
            
            successful_patients = 0
            
            # Process all patients with full data entry
            for patient in patients:
                if self.process_patient_with_data_entry(patient, year, month):
                    successful_patients += 1
                    self.logger.info(f"Successfully processed patient with data entry: {patient['name']}")
                else:
                    self.logger.error(f"Failed to process patient with data entry: {patient['name']}")
            
            return successful_patients
            
        except Exception as e:
            self.logger.error(f"Tariff group processing failed: {e}")
            return 0
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.logger.info("WebDriver closed")


def run_automation():
    """Main function to run the automation - processes tariffs B/C first with data entry"""
    # Load configuration
    config = ConfigManager()
    
    if not config.is_configured():
        print("Configuration is incomplete. Please run config_manager.py first.")
        return
    
    # Load Excel data - automatically find Excel file in current directory
    processor = ExcelProcessor()
    
    # Look for Excel files in the current directory
    import os
    import glob
    
    excel_files = glob.glob("*.xlsx")
    if not excel_files:
        print("❌ No Excel file found in the current directory.")
        print("Please ensure the Excel file (Export_AsFam AG_*.xlsx) is in the same directory as this script.")
        return
    
    # Use the first Excel file found (or the one matching the pattern)
    file_path = excel_files[0]
    if len(excel_files) > 1:
        # Prefer files matching the AsFam export pattern
        for f in excel_files:
            if "Export_AsFam" in f or "AsFam" in f:
                file_path = f
                break
    
    print(f"📄 Found Excel file: {file_path}")
    
    if not processor.load_excel_file(file_path):
        print("❌ Failed to load Excel file.")
        return
    
    processor.print_summary()
    
    # Validate data
    validation = processor.validate_data()
    if not validation['valid']:
        print("Data validation failed. Please fix the errors and try again.")
        return
    
    # Get month/year
    year, month = processor.get_month_year()
    
    # Initialize automation
    automation = AsFamAutomation(config)
    
    try:
        automation.setup_driver()
        
        # Process tariffs B/C first with full data entry
        print(f"\n=== PROCESSING TARIFFS B/C FIRST ===")
        
        # Process tariff B patients with data entry
        tariff_b_patients = processor.get_patients_by_tariff('b')
        if tariff_b_patients:
            print(f"\n📊 Processing {len(tariff_b_patients)} tariff B patients with data entry...")
            user_creds_bc = config.get_user_creds_bc()
            successful_b = automation.process_tariff_group(tariff_b_patients, user_creds_bc, year, month)
            print(f"✅ Successfully processed {successful_b}/{len(tariff_b_patients)} tariff B patients")
        else:
            print("ℹ️  No tariff B patients found")
        
        # Process tariff C patients with data entry
        tariff_c_patients = processor.get_patients_by_tariff('c')
        if tariff_c_patients:
            print(f"\n📊 Processing {len(tariff_c_patients)} tariff C patients with data entry...")
            user_creds_bc = config.get_user_creds_bc()
            successful_c = automation.process_tariff_group(tariff_c_patients, user_creds_bc, year, month)
            print(f"✅ Successfully processed {successful_c}/{len(tariff_c_patients)} tariff C patients")
        else:
            print("ℹ️  No tariff C patients found")
        
        # LOGOUT before switching to Tariff A with different user
        print(f"\n🔓 Logging out before switching to Tariff A user...")
        automation.logout()
        time.sleep(3)  # Wait for logout to complete
        
        # Process tariff A last with full data entry using separate user
        print(f"\n=== PROCESSING TARIFF A LAST ===")
        tariff_a_patients = processor.get_patients_by_tariff('a')
        if tariff_a_patients:
            print(f"\n💳 Processing {len(tariff_a_patients)} tariff A patients with data entry...")
            user_creds_a = config.get_user_creds_a()
            successful_a = automation.process_tariff_group(tariff_a_patients, user_creds_a, year, month)
            print(f"✅ Successfully processed {successful_a}/{len(tariff_a_patients)} tariff A patients")
        else:
            print("ℹ️  No tariff A patients found")
        
        print(f"\n🎉 Automation completed! Processed all tariff groups in correct order.")
        
    except Exception as e:
        print(f"❌ Automation failed: {e}")
        automation.logger.error(f"Automation failed: {e}")
    
    finally:
        automation.close()


if __name__ == "__main__":
    run_automation()
