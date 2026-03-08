"""
Turnstile Test with Undetected ChromeDriver
============================================
Uses Selenium with undetected-chromedriver to bypass bot detection.

Installation:
    pip install undetected-chromedriver selenium

Usage:
    python turnstile_undetected_test.py
    python turnstile_undetected_test.py --headless
"""

import time
import argparse
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def test_turnstile(headless: bool = False):
    """
    Test Turnstile with undetected ChromeDriver.
    
    Args:
        headless: Run in headless mode
    """
    url = "https://cd.captchaaiplus.com/turnstile.html"
    
    print(f"\n{'='*60}")
    print(f"🧪 Turnstile Test with Undetected ChromeDriver ({'Headless' if headless else 'Visible'})")
    print(f"{'='*60}\n")
    
    # Configure undetected ChromeDriver options
    options = uc.ChromeOptions()
    
    # Don't add headless or automation flags - let undetected-chromedriver handle it
    # Minimal options for better compatibility
    if headless:
        print("⚠️  Warning: Headless mode may not work well with undetected-chromedriver")
        options.add_argument('--headless=new')
    
    try:
        print("🚀 Launching undetected Chrome...")
        # Initialize with version_main=145 to match installed Chrome
        driver = uc.Chrome(
            options=options if headless else None,
            version_main=145
        )
        
        print("🎭 Undetected ChromeDriver initialized!")
        
        # Navigate to the URL
        print(f"📄 Navigating to {url}...")
        driver.get(url)
        print("✅ Page loaded\n")
        
        # Wait for page to settle
        time.sleep(5)
        
        # Wait for Turnstile widget
        print("⏳ Waiting for Turnstile widget...")
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "cf-turnstile"))
            )
            print("✅ Widget found\n")
        except Exception as e:
            print(f"❌ Widget not found! Error: {e}")
            print("⚠️  Page source preview:")
            print(driver.page_source[:500])
            return False
        
        # Wait for token
        print("⏳ Waiting for verification (max 40s)...")
        token = None
        
        for i in range(40):
            try:
                token_input = driver.find_element(By.NAME, "cf-turnstile-response")
                token = token_input.get_attribute('value')
                
                if token and len(token) > 0:
                    print(f"✅ Verified! Token length: {len(token)}\n")
                    break
            except:
                pass
            
            time.sleep(1)
            if (i + 1) % 5 == 0:
                print(f"   Still waiting... ({i + 1}s)")
        
        if not token:
            print("❌ FAILED: No token received after 40 seconds\n")
            print("💡 Even undetected-chromedriver cannot bypass this Turnstile configuration.")
            print("   Consider using a CAPTCHA solving service for production.\n")
            return False
        
        # Display token
        print(f"{'─'*60}")
        print(f"🔑 TURNSTILE TOKEN:")
        print(f"{'─'*60}")
        print(f"{token[:100]}...")
        print(f"{'─'*60}\n")
        
        # Click submit
        print("🖱️  Clicking submit...")
        submit_button = driver.find_element(By.CSS_SELECTOR, 'input[type="submit"]')
        submit_button.click()
        time.sleep(2)
        
        # Check result
        try:
            result_element = driver.find_element(By.ID, "result")
            result_text = result_element.text
            print(f"📋 Result: {result_text}\n")
            
            if "Success" in result_text or "✅" in result_text:
                print("🎉 SUCCESS!\n")
                return True
        except:
            pass
        
        print("❌ FAILED: Unexpected response\n")
        return False
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}\n")
        return False
    finally:
        if 'driver' in locals():
            driver.quit()


def main():
    parser = argparse.ArgumentParser(description='Turnstile test with undetected ChromeDriver')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    args = parser.parse_args()
    
    success = test_turnstile(headless=args.headless)
    
    print(f"{'='*60}")
    print(f"Result: {'✅ SUCCESS' if success else '❌ FAILED'}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
