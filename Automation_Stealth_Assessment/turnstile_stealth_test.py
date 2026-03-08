"""
Turnstile Automation Test - Stealth Enhanced Version
Uses playwright-stealth for better headless detection bypass

INSTALLATION REQUIRED:
    pip install playwright-stealth

This script uses the playwright-stealth library to patch Playwright
and remove common headless browser detection signals.

Expected Results:
- Visible Mode: 80-100% success
- Headless Mode: 20-40% success (much better than 0%)
"""

import asyncio
from playwright.async_api import async_playwright
from datetime import datetime
from pathlib import Path

# Import playwright-stealth
try:
    from playwright_stealth import stealth_async
    STEALTH_AVAILABLE = True
except ImportError:
    STEALTH_AVAILABLE = False
    print("⚠️  WARNING: playwright-stealth not installed!")
    print("    Install with: pip install playwright-stealth")
    print("    Falling back to basic stealth...")


class TurnstileStealthTest:
    def __init__(self, headless=False, max_attempts=10):
        self.url = 'https://cd.captchaaiplus.com/turnstile.html'
        self.headless = headless
        self.max_attempts = max_attempts
        self.browser = None
        self.results = []
        
    async def setup(self):
        """Initialize the browser"""
        print("\n" + "="*70)
        print("🚀 Starting Turnstile Automation Test (STEALTH ENHANCED)")
        print("="*70)
        print(f"Mode: {'Headless' if self.headless else 'Visible Browser'}")
        print(f"Target URL: {self.url}")
        print(f"Attempts: {self.max_attempts}")
        print(f"Stealth Library: {'✅ Enabled' if STEALTH_AVAILABLE else '❌ Not Available'}")
        print("="*70)
        
        playwright = await async_playwright().start()
        
        # Launch browser with stealth-friendly arguments
        launch_args = [
            '--disable-blink-features=AutomationControlled',  # Critical for stealth
            '--no-sandbox',
        ]
        
        if self.headless:
            # Additional args for headless mode
            launch_args.extend([
                '--disable-gpu',
                '--window-size=1280,720',
                '--disable-background-networking',
                '--disable-default-apps',
                '--disable-extensions',
                '--disable-sync',
                '--metrics-recording-only',
                '--mute-audio',
                '--no-first-run',
                '--safebrowsing-disable-auto-update',
            ])
        
        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            args=launch_args
        )
        
        print("✅ Browser initialized successfully")
        if STEALTH_AVAILABLE:
            print("🎭 Stealth patches will be applied to each page")
        
    async def attempt_verification(self, attempt_number):
        """
        Attempt to solve Turnstile CAPTCHA with stealth techniques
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
            
            # Create fresh context with realistic options
            print("🆕 Creating fresh browser context...")
            context_options = {
                'viewport': {'width': 1280, 'height': 720},
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'locale': 'en-US',
                'timezone_id': 'America/New_York',
            }
            
            context = await self.browser.new_context(**context_options)
            
            # Create page
            print("🆕 Creating fresh page...")
            page = await context.new_page()
            
            # Apply playwright-stealth patches
            if STEALTH_AVAILABLE:
                print("🎭 Applying stealth patches...")
                await stealth_async(page)
            else:
                # Fallback basic stealth
                await page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                    window.chrome = {
                        runtime: {}
                    };
                """)
            
            page.set_default_timeout(60000)
            
            # Navigate to page
            print("📄 Loading page...")
            await page.goto(self.url, wait_until='domcontentloaded', timeout=30000)
            print("✅ Page loaded")
            
            await asyncio.sleep(2)
            
            # Wait for Turnstile widget
            print("⏳ Waiting for Turnstile widget...")
            await page.wait_for_selector('.cf-turnstile', timeout=10000)
            print("✅ Turnstile widget found")
            
            # Wait for verification with checkbox fallback
            print("⏳ Waiting for Turnstile verification...")
            token = None
            checkbox_clicked = False
            
            for i in range(45):  # 45 seconds max
                # Check for token
                token_input = await page.query_selector('input[name="cf-turnstile-response"]')
                if token_input:
                    token = await token_input.get_attribute('value')
                    if token and len(token) > 0:
                        print(f"✅ Turnstile verified! Token received (length: {len(token)})")
                        break
                
                # Checkbox fallback after 10 seconds
                if i >= 10 and not checkbox_clicked:
                    try:
                        iframes = await page.query_selector_all('iframe')
                        for iframe_element in iframes:
                            try:
                                frame = await iframe_element.content_frame()
                                if not frame:
                                    continue
                                
                                # Try clicking various elements
                                for selector in ['input[type="checkbox"]', '[role="checkbox"]', 'label', 'body']:
                                    try:
                                        element = await frame.query_selector(selector)
                                        if element and await element.is_visible():
                                            print(f"⚠️  Clicking manual verification element ({selector})...")
                                            await element.click()
                                            checkbox_clicked = True
                                            await asyncio.sleep(3)
                                            print("✅ Element clicked, waiting for verification...")
                                            break
                                    except Exception:
                                        continue
                                
                                if checkbox_clicked:
                                    break
                            except Exception:
                                continue
                    except Exception:
                        pass
                
                await asyncio.sleep(1)
                if (i + 1) % 5 == 0:
                    status = "after checkbox click" if checkbox_clicked else "for auto-verify"
                    print(f"   Still waiting {status}... ({i + 1}s)")
            
            if not token:
                raise Exception("Turnstile verification timeout after 45 seconds")
            
            result['token'] = token
            print(f"🔑 Token (first 50 chars): {token[:50]}...")
            
            # Click submit
            print("🖱️  Clicking submit button...")
            await page.click('input[type="submit"]')
            print("✅ Submit button clicked")
            
            # Wait for success message
            print("⏳ Waiting for success message...")
            await asyncio.sleep(2)
            
            # Get result message
            result_elem = await page.query_selector('#result')
            if result_elem:
                message = await result_elem.text_content()
                print(f"📋 Result message: {message}")
                
                if 'Success' in message or 'verified' in message:
                    result['success'] = True
                    print("🎉 SUCCESS!")
                else:
                    raise Exception(f"Unexpected result: {message}")
            else:
                raise Exception("Result message not found")
                
        except Exception as e:
            result['error'] = str(e)
            print(f"❌ FAILED: {e}")
            
        finally:
            # Calculate duration
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            result['duration_seconds'] = round(duration, 2)
            print(f"⏱️  Duration: {duration:.2f}s")
            
            # Cleanup
            if page:
                await page.close()
            if context:
                await context.close()
            
            self.results.append(result)
            
        return result
    
    async def run_test(self):
        """Run multiple verification attempts"""
        await self.setup()
        
        print("\n💡 Creating fresh context for each attempt to avoid fingerprinting\n")
        
        for attempt in range(1, self.max_attempts + 1):
            await self.attempt_verification(attempt)
            
            # Wait between attempts
            if attempt < self.max_attempts:
                print("\n⏸️  Waiting 3 seconds before next attempt...")
                await asyncio.sleep(3)
        
        # Print summary
        self.print_summary()
        
        # Cleanup
        await self.browser.close()
    
    def print_summary(self):
        """Print test results summary"""
        print("\n" + "="*70)
        print("📊 TEST RESULTS SUMMARY")
        print("="*70)
        print(f"Mode: {'Headless' if self.headless else 'Visible Browser'} ({'WITH' if STEALTH_AVAILABLE else 'WITHOUT'} stealth lib)")
        print(f"Total Attempts: {len(self.results)}")
        
        successful = [r for r in self.results if r['success']]
        failed = [r for r in self.results if not r['success']]
        
        print(f"Successful: {len(successful)} ✅")
        print(f"Failed: {len(failed)} ❌")
        
        if self.results:
            success_rate = (len(successful) / len(self.results)) * 100
            print(f"\n🎯 Success Rate: {success_rate:.1f}%")
            
            if success_rate >= 60:
                print("✅ SUCCESS: Target rate (60%) achieved! 🎉")
            else:
                print("❌ FAILURE: Did not meet target rate (60%)")
        
        # Individual results
        print("\n📋 Individual Attempt Details:")
        print("─"*70)
        for r in self.results:
            status = "✅" if r['success'] else "❌"
            token_display = f"{r['token'][:32]}..." if r['token'] else f"None - {r['error']}"
            print(f"  {status} Attempt {r['attempt']}: {r['duration_seconds']}s | Token: {token_display}")
        print("="*70)


async def main():
    """Run tests in both modes"""
    
    if not STEALTH_AVAILABLE:
        print("\n" + "!"*70)
        print("⚠️  IMPORTANT: playwright-stealth is NOT installed!")
        print("!"*70)
        print("\nInstall it with:")
        print("    pip install playwright-stealth")
        print("\nContinuing with basic stealth (lower success rate expected)...\n")
        await asyncio.sleep(3)
    
    # Test visible mode first
    print("\n🔹 TEST 1: VISIBLE BROWSER MODE\n")
    visible_test = TurnstileStealthTest(headless=False, max_attempts=10)
    await visible_test.run_test()
    
    # Wait before headless test
    print("\n⏸️  Waiting 10 seconds before headless test...\n")
    await asyncio.sleep(10)
    
    # Test headless mode
    print("\n🔹 TEST 2: HEADLESS MODE (STEALTH ENHANCED)\n")
    headless_test = TurnstileStealthTest(headless=True, max_attempts=10)
    await headless_test.run_test()
    
    # Final comparison
    visible_success = len([r for r in visible_test.results if r['success']])
    headless_success = len([r for r in headless_test.results if r['success']])
    visible_rate = (visible_success / 10) * 100
    headless_rate = (headless_success / 10) * 100
    
    print("\n" + "="*70)
    print(" FINAL COMPARISON")
    print("="*70)
    print(f"Visible Mode:   {visible_success}/10 ({visible_rate:.1f}%)")
    print(f"Headless Mode:  {headless_success}/10 ({headless_rate:.1f}%)")
    
    if headless_rate > 0:
        improvement = headless_rate
        print(f"\n🎉 Headless improvement: {improvement:.1f}% (up from 0%)")
    
    best_mode = "Visible" if visible_rate >= headless_rate else "Headless"
    best_rate = max(visible_rate, headless_rate)
    print(f"\n🏆 Best Mode: {best_mode} ({best_rate:.1f}%)")
    print("="*70)


if __name__ == "__main__":
    asyncio.run(main())
