"""
Simple Turnstile Test - Single Attempt
=======================================
Quick test script for debugging Turnstile automation.

Usage:
    python turnstile_simple_test.py
    python turnstile_simple_test.py --headless
"""

import sys
import asyncio
import argparse
from playwright.async_api import async_playwright

# Try to import playwright-stealth
try:
    import playwright_stealth
    STEALTH_AVAILABLE = True
except Exception as e:
    STEALTH_AVAILABLE = False
    print("⚠️  WARNING: playwright-stealth not installed!\n    Install with: pip install playwright-stealth")


async def test_turnstile(headless: bool = False):
    """
    Simple single-attempt Turnstile test.
    
    Args:
        headless: Run in headless mode
    """
    url = "https://cd.captchaaiplus.com/turnstile.html"
    
    print(f"\n{'='*60}")
    print(f"🧪 Simple Turnstile Test ({'Headless' if headless else 'Visible'})")
    print(f"{'='*60}\n")
    
    async with async_playwright() as p:
        # Launch browser with minimal, non-suspicious arguments
        print("🚀 Launching browser...")
        
        # Option 1: Use Chromium (default)
        browser = await p.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-first-run',
                '--no-service-autorun',
                '--password-store=basic',
            ]
        )
        
        # Option 2: Use actual Chrome (uncomment below and comment above if Chrome is installed)
        # Requires Chrome to be installed on your system
        # browser = await p.chromium.launch(
        #     headless=headless,
        #     channel='chrome',  # Uses installed Chrome instead of Chromium
        #     args=[
        #         '--disable-blink-features=AutomationControlled',
        #     ]
        # )

        # Create context with minimal, realistic settings
        context = await browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
        )

        page = await context.new_page()
        page.set_default_timeout(60000)

        # Apply playwright-stealth if available
        if STEALTH_AVAILABLE:
            # Try to use the Stealth class and its apply_stealth_async method
            try:
                from playwright_stealth import Stealth
                stealth_instance = Stealth()
                await stealth_instance.apply_stealth_async(context)
                print("🎭 Playwright-stealth applied!")
            except Exception as e:
                print(f"⚠️  Stealth apply failed: {e}")
                await context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                """)
        else:
            # Fallback: basic stealth script
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)
            print("⚠️  playwright-stealth not available, using basic stealth script.")
        
        try:
            # Navigate
            print(f"📄 Navigating to {url}...")
            await page.goto(url, wait_until='domcontentloaded', timeout=30000)
            print("✅ Page loaded\n")
            
            # Wait for page to settle
            await asyncio.sleep(3)
            
            # Wait for Turnstile widget
            print("⏳ Waiting for Turnstile widget...")
            await page.wait_for_selector('.cf-turnstile', timeout=10000)
            print("✅ Widget found\n")
            
            # Wait for token
            print("⏳ Waiting for verification (max 30s, auto-fallback to manual)...")
            token = None
            checkbox_clicked = False
            
            for i in range(40):  # Increased to 40 seconds to give more time for auto-verification
                # Check if token is ready
                token_input = await page.query_selector('input[name="cf-turnstile-response"]')
                if token_input:
                    token = await token_input.get_attribute('value')
                    if token and len(token) > 0:
                        print(f"✅ Verified! Token length: {len(token)}\n")
                        break

                await asyncio.sleep(1)
                if (i + 1) % 5 == 0:
                    print(f"   Still waiting... ({i + 1}s)")
            
            if not token:
                print("❌ FAILED: No token received after 40 seconds\n")
                print("💡 Diagnosis: Cloudflare is detecting automation even before interaction.")
                print("   If manual checkbox click also fails, the browser fingerprint is compromised.")
                print("\n📌 Next steps to try:")
                print("   1. Install 'playwright-extra' and 'puppeteer-extra-plugin-stealth' for advanced evasions")
                print("   2. Use residential proxies to avoid IP-based blocking")
                print("   3. Try 'undetected-playwright' package for better stealth")
                print("   4. Use actual Chrome (not Chromium) with a real user profile\n")
                return False
            
            # Display token
            print(f"{'─'*60}")
            print(f"🔑 TURNSTILE TOKEN:")
            print(f"{'─'*60}")
            print(f"{token[:100]}...")
            print(f"{'─'*60}\n")
            
            # Click submit
            print("🖱️  Clicking submit...")
            submit_button = await page.query_selector('input[type="submit"]')
            await submit_button.click()
            await asyncio.sleep(2)
            
            # Check result
            result_element = await page.query_selector('#result')
            if result_element:
                result_text = await result_element.inner_text()
                print(f"📋 Result: {result_text}\n")
                
                if "Success" in result_text or "✅" in result_text:
                    print("🎉 SUCCESS!\n")
                    return True
            
            print("❌ FAILED: Unexpected response\n")
            return False
            
        except Exception as e:
            print(f"❌ ERROR: {str(e)}\n")
            return False
        finally:
            await browser.close()


async def main():
    parser = argparse.ArgumentParser(description='Simple Turnstile test')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    args = parser.parse_args()
    
    success = await test_turnstile(headless=args.headless)
    
    print(f"{'='*60}")
    print(f"Result: {'✅ SUCCESS' if success else '❌ FAILED'}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    asyncio.run(main())
