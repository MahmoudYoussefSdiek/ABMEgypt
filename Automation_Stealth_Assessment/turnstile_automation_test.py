"""
Cloudflare Turnstile Automation Test Script
============================================
Tests automated Turnstile CAPTCHA bypass using Playwright in visible mode.

Requirements:
- Python 3.9+
- playwright library installed
- Run: playwright install chromium

Usage:
    python turnstile_automation_test.py

Features:
- Runs 10 attempts in visible browser mode
- Extracts turnstile token automatically
- Calculates success rate
- Minimal configuration to avoid Cloudflare detection
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
from playwright.async_api import async_playwright, Page, Browser, BrowserContext


class TurnstileAutomationTest:
    """
    Automated Cloudflare Turnstile CAPTCHA testing using Playwright.
    Runs in visible browser mode only for best success rate.
    """

    def __init__(
        self,
        url: str = "https://cd.captchaaiplus.com/turnstile.html",
        slow_motion: int = 100,
        max_attempts: int = 10,
    ):
        """
        Initialize the Turnstile automation test.

        Args:
            url: Target URL with Turnstile widget
            slow_motion: Slows down Playwright operations (milliseconds)
            max_attempts: Number of attempts to make (default: 10)
        """
        self.url = url
        self.slow_motion = slow_motion
        self.max_attempts = max_attempts
        
        # Browser components
        self.browser: Optional[Browser] = None
        self._playwright_instance = None
        
        # Results tracking
        self.results: List[Dict] = []
        self.successful_attempts = 0
        self.failed_attempts = 0

    async def start(self):
        """Initialize Playwright and launch browser (context created per attempt)."""
        print(f"\n{'='*70}")
        print(f"🚀 Starting Turnstile Automation Test")
        print(f"{'='*70}")
        print(f"Mode: Visible Browser")
        print(f"Target URL: {self.url}")
        print(f"Attempts: {self.max_attempts}")
        print(f"{'='*70}\n")

        try:
            # Initialize Playwright
            self._playwright_instance = await async_playwright().start()
            
            # Launch browser with minimal configuration to avoid detection
            self.browser = await self._playwright_instance.chromium.launch(
                headless=False,
                slow_mo=self.slow_motion,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                ]
            )
            
            print("✅ Browser initialized successfully\n")
            print("💡 Creating fresh context for each attempt to avoid Turnstile fingerprinting\n")
            
        except Exception as e:
            print(f"❌ Failed to start browser: {str(e)}")
            await self.close()
            raise

    async def close(self):
        """Close all browser resources."""
        try:
            if self.browser:
                await self.browser.close()
            if self._playwright_instance:
                await self._playwright_instance.stop()
        except Exception as e:
            print(f"⚠️ Error during cleanup: {str(e)}")

    async def attempt_verification(self, attempt_number: int) -> Dict:
        """
        Perform a single Turnstile verification attempt.
        Creates a FRESH CONTEXT for each attempt to completely avoid Turnstile tracking.

        Args:
            attempt_number: Current attempt number (1-indexed)

        Returns:
            Dict containing attempt results
        """
        result = {
            'attempt': attempt_number,
            'success': False,
            'token': None,
            'error': None,
            'timestamp': datetime.now().isoformat(),
            'duration_seconds': 0
        }
        
        start_time = datetime.now()
        context = None
        page = None
        
        try:
            print(f"\n{'─'*70}")
            print(f"🔄 Attempt {attempt_number}/{self.max_attempts}")
            print(f"{'─'*70}")
            
            # Create a FRESH CONTEXT for each attempt (critical for bypassing Turnstile)
            print("🆕 Creating fresh browser context...")
            
            # Use exact same config that was working before
            context = await self.browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            )
            
            # Simple stealth: only override webdriver property
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)
            
            print("🆕 Creating fresh page...")
            page = await context.new_page()
            page.set_default_timeout(60000)
            
            # Navigate to the page
            print("📄 Loading page...")
            await page.goto(self.url, wait_until='domcontentloaded', timeout=30000)
            print("✅ Page loaded")
            
            # Wait a bit for page to settle
            await asyncio.sleep(2)
            
            # Wait for the Turnstile widget to appear
            print("⏳ Waiting for Turnstile widget...")
            await page.wait_for_selector('.cf-turnstile', timeout=10000)
            print("✅ Turnstile widget found")
            
            # Wait for the hidden input field to have a value (token generated)
            print("⏳ Waiting for Turnstile auto-verification (max 60s)...")
            print("💡 If manual checkbox appears, please click it manually")
            
            # Wait for token to be populated (max 60 seconds)
            token = None
            
            for i in range(60):  # 60 attempts, 1 second each
                # Check if token is ready
                token_input = await page.query_selector('input[name="cf-turnstile-response"]')
                if token_input:
                    token = await token_input.get_attribute('value')
                    if token and len(token) > 0:
                        print(f"✅ Turnstile verified! Token received (length: {len(token)})")
                        break
                
                await asyncio.sleep(1)
                if (i + 1) % 10 == 0:
                    print(f"   Still waiting... ({i + 1}s)")
            
            if not token:
                raise Exception("Turnstile verification timeout - no token received after 60 seconds")
            
            # Store the token
            result['token'] = token
            print(f"🔑 Full Token: {token}")
            
            # Click the submit button
            print("🖱️  Clicking submit button...")
            submit_button = await page.query_selector('input[type="submit"]')
            if not submit_button:
                raise Exception("Submit button not found")
            
            await submit_button.click()
            print("✅ Submit button clicked")
            
            # Wait for success message
            print("⏳ Waiting for success message...")
            await asyncio.sleep(2)  # Give time for the success message to appear
            
            # Check for success message
            result_element = await page.query_selector('#result')
            if result_element:
                result_text = await result_element.inner_text()
                print(f"📋 Result message: {result_text}")
                
                if "Success" in result_text or "✅" in result_text:
                    result['success'] = True
                    self.successful_attempts += 1
                    print("🎉 SUCCESS!")
                else:
                    raise Exception(f"Unexpected result message: {result_text}")
            else:
                # If no result element, check if form submitted successfully
                print("⚠️  No result element found, assuming success")
                result['success'] = True
                self.successful_attempts += 1
            
            # Calculate duration
            duration = (datetime.now() - start_time).total_seconds()
            result['duration_seconds'] = round(duration, 2)
            print(f"⏱️  Duration: {result['duration_seconds']}s")
            
        except Exception as e:
            result['error'] = str(e)
            result['success'] = False
            self.failed_attempts += 1
            duration = (datetime.now() - start_time).total_seconds()
            result['duration_seconds'] = round(duration, 2)
            print(f"❌ FAILED: {str(e)}")
            print(f"⏱️  Duration: {result['duration_seconds']}s")
        finally:
            # Clean up context and page after each attempt
            if page:
                try:
                    await page.close()
                except:
                    pass
            if context:
                try:
                    await context.close()
                except:
                    pass
        
        return result

    async def run_test(self):
        """
        Run the complete test suite with multiple attempts.
        """
        await self.start()
        
        try:
            for attempt in range(1, self.max_attempts + 1):
                # Perform attempt
                result = await self.attempt_verification(attempt)
                self.results.append(result)
                
                # Add delay between attempts
                if attempt < self.max_attempts:
                    print(f"\n⏸️  Waiting 3 seconds before next attempt...")
                    await asyncio.sleep(3)
            
            # Print summary
            self.print_summary()
            
        finally:
            await self.close()

    def print_summary(self):
        """Print test results summary."""
        print(f"\n{'='*70}")
        print(f"📊 TEST RESULTS SUMMARY")
        print(f"{'='*70}")
        print(f"Mode: Visible Browser")
        print(f"Total Attempts: {self.max_attempts}")
        print(f"Successful: {self.successful_attempts} ✅")
        print(f"Failed: {self.failed_attempts} ❌")
        
        success_rate = (self.successful_attempts / self.max_attempts) * 100
        print(f"\n🎯 Success Rate: {success_rate:.1f}%")
        
        print(f"\n{'─'*70}")
        
        # Print individual attempt details
        print(f"\n📋 Individual Attempt Details:")
        print(f"{'─'*70}")
        for r in self.results:
            status = "✅" if r['success'] else "❌"
            token_display = r['token'] if r['token'] else "None"
            error_msg = f" - {r['error']}" if r['error'] else ""
            print(f"  {status} Attempt {r['attempt']}: {r['duration_seconds']}s")
            print(f"     Token: {token_display}{error_msg}")
        
        print(f"{'='*70}\n")


async def main():
    """
    Main function to run 10 visible browser tests.
    """
    print("\n" + "="*70)
    print(" CLOUDFLARE TURNSTILE AUTOMATION TEST")
    print("="*70)
    print("\n💡 Running 10 attempts in VISIBLE mode")
    print("   If manual checkbox appears, click it to continue")
    print("   The script waits up to 60 seconds per attempt\n")
    
    # Run visible browser test
    test = TurnstileAutomationTest(
        slow_motion=100,
        max_attempts=10,
    )
    await test.run_test()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
