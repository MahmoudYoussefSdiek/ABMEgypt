"""
Turnstile Network Interception - Task 2
========================================
Blocks Turnstile from loading while capturing its configuration details,
then injects a pre-solved token to bypass verification.

Requirements:
- Python 3.9+
- playwright library installed
- Run: playwright install chromium

Workflow:
1. Run get_fresh_token.py first to get a fresh token
2. Token is automatically saved to fresh_token.txt
3. Run this script - it will use the fresh token automatically!

Usage:
    python turnstile_interception.py
    python turnstile_interception.py --token "your-token-here"  # Override

Features:
- Automatically reads fresh token from fresh_token.txt
- Intercepts and blocks Turnstile scripts from loading
- Captures Turnstile configuration (sitekey, pageaction, cdata, pagedata)
- Injects pre-solved token
- Submits form and gets "Success!" without Turnstile appearing
- Proves complete bypass of visual CAPTCHA widget
"""

import asyncio
import argparse
import re
from pathlib import Path
from playwright.async_api import async_playwright, Route


# Default token (fallback if no fresh_token.txt exists)
DEFAULT_TOKEN = "0.i16gK-VUdlUHcoDV6b_3H0caso0cyn7azf72I7OYClBzv1QW4BY4OlL6Ne4S2jtpufJRNSFQ64aJAstnZ-DNEETGJFZZof2VraNxb2geC_X1ekIRE1LjmqCm0Ls44Glf1C78MY96om7pNf9DTc3jeCg0KZjG1nnssgzkHJuFNhw0-9DcjxSF62vzYc8h2av4mQeLyf6G8LIYyyUkOg_ocRjpZVWwethmAxYEfNvEZ5yr0c2e4yYjKio8hucoDQBqBIB5BVFDZT0MPEv_h6scgx2qmzksMnJzz-_vxL_PGOMdU5IK3vTf68N2zJ9uhFMmjy_ZJkm7aixvXzQIhFfBTU5z4hxZkZB4aCOTu85QonmIX1xSCTjqDUNfsQ2e69JRoTtRpE9r2KxKCh4M2ETPWe6ddmAYuGnWRcQUfml_KVKZOaaNfJzBUNXuiSKZFBOcWlt6s29TowWU5VmEbHOz9JC1hwlUkD8mOmhwya4zxC80_1FCP9ibvWe-i3KjmjgjtT0dm82UhcSULB6ZrEvChCcZE7B3za7RVDKzBurGDY4UEgGauERkyMm8dzwQh3hKqqaQtqqpHngLds1Wyh0C9iEaq2KewTa4MANgd3RLCrebAKSY3gKRDvY_yN-GsvEY7OmQpXms3gIgZpolv8JrHK6HzjZJJj2_kkE3yxt4FFiYOZBPYncRZStHXjo05utTQfjmUxBfMuCYCUXM_PBYXpaQevQikiqSFWzcFq5RRVRgcb60zH2-2iF7hE3BaVroswX1hTJwQUtsCHGhSDCCB6wo2U5UA0FRBqcdSXGvyL2tI3ZVO5mukrsH4C1xuJCI9SP2w4f475KvCJYM2m4Ndeoa0qvpdT8xz3RW3tBBGzQ._hGzVSjsgISkdLSFgxUJHQ.7190078acf6dadd3e219f6d98c52a45e4a749a78352c076dde4e8c3d0c9334d0"


def load_fresh_token():
    """
    Load token from fresh_token.txt if it exists.
    
    Returns:
        str: Fresh token from file, or DEFAULT_TOKEN if file doesn't exist
    """
    # Look for fresh_token.txt in parent directory (Automation_Stealth_Assessment folder)
    token_file = Path(__file__).parent.parent / "Automation_Stealth_Assessment" / "fresh_token.txt"
    
    if token_file.exists():
        try:
            token = token_file.read_text(encoding='utf-8').strip()
            if token:
                print(f"✅ Loaded fresh token from: {token_file}")
                print(f"   Token length: {len(token)} characters")
                return token
        except Exception as e:
            print(f"⚠️  Could not read token file: {e}")
    
    print("⚠️  No fresh_token.txt found - using default token")
    print("   Run get_fresh_token.py first for best results!")
    return DEFAULT_TOKEN


class TurnstileInterceptor:
    """
    Intercepts Turnstile CAPTCHA and injects pre-solved token.
    """
    
    def __init__(self, token: str = DEFAULT_TOKEN):
        """
        Initialize the interceptor.
        
        Args:
            token: Pre-solved Turnstile token from Task 1
        """
        self.token = token
        self.captured_config = {
            'sitekey': None,
            'pageaction': None,
            'cdata': None,
            'pagedata': None,
        }
        self.blocked_requests = []
    
    async def intercept_route(self, route: Route):
        """
        Route handler to block Turnstile scripts.
        
        Args:
            route: Playwright route object
        """
        url = route.request.url
        
        # Block only Cloudflare Turnstile CDN scripts, not the main page
        # Allow the main page (cd.captchaaiplus.com) to load
        if 'challenges.cloudflare.com' in url:
            print(f"🚫 Blocked: {url}")
            self.blocked_requests.append(url)
            # Abort the request (prevent script from loading)
            await route.abort()
        else:
            # Allow other requests (including the main page)
            await route.continue_()
    
    async def capture_turnstile_config(self, page):
        """
        Extract Turnstile configuration from the page HTML.
        
        Args:
            page: Playwright page object
            
        Returns:
            Dict with captured configuration
        """
        print("\n🔍 Capturing Turnstile configuration from page...")
        
        # Get the page HTML
        html = await page.content()
        
        # Extract sitekey from the turnstile div
        sitekey_match = re.search(r'data-sitekey="([^"]+)"', html)
        if sitekey_match:
            self.captured_config['sitekey'] = sitekey_match.group(1)
            print(f"✅ Sitekey: {self.captured_config['sitekey']}")
        
        # Extract other optional parameters
        action_match = re.search(r'data-action="([^"]+)"', html)
        if action_match:
            self.captured_config['pageaction'] = action_match.group(1)
            print(f"✅ Page Action: {self.captured_config['pageaction']}")
        
        cdata_match = re.search(r'data-cdata="([^"]+)"', html)
        if cdata_match:
            self.captured_config['cdata'] = cdata_match.group(1)
            print(f"✅ CData: {self.captured_config['cdata']}")
        
        # Check for pagedata (might be in different format)
        pagedata_match = re.search(r'data-pagedata="([^"]+)"', html)
        if pagedata_match:
            self.captured_config['pagedata'] = pagedata_match.group(1)
            print(f"✅ Page Data: {self.captured_config['pagedata']}")
        
        # Also try to extract from JavaScript if present
        try:
            config = await page.evaluate("""
                () => {
                    const widget = document.querySelector('.cf-turnstile');
                    if (!widget) return {};
                    return {
                        sitekey: widget.getAttribute('data-sitekey'),
                        action: widget.getAttribute('data-action'),
                        cdata: widget.getAttribute('data-cdata'),
                        pagedata: widget.getAttribute('data-pagedata'),
                    };
                }
            """)
            
            # Update with any found values
            if config.get('sitekey') and not self.captured_config['sitekey']:
                self.captured_config['sitekey'] = config['sitekey']
            if config.get('action'):
                self.captured_config['pageaction'] = config['action']
            if config.get('cdata'):
                self.captured_config['cdata'] = config['cdata']
            if config.get('pagedata'):
                self.captured_config['pagedata'] = config['pagedata']
                
        except Exception as e:
            print(f"⚠️  Could not extract from DOM: {e}")
        
        return self.captured_config
    
    async def inject_token(self, page):
        """
        Inject the pre-solved token into the hidden input field.
        
        Args:
            page: Playwright page object
        """
        print(f"\n💉 Injecting pre-solved token...")
        print(f"🔑 Token length: {len(self.token)} characters")
        
        # Inject token into the hidden input
        await page.evaluate(f"""
            () => {{
                // Find or create the hidden input for the token
                let input = document.querySelector('input[name="cf-turnstile-response"]');
                if (!input) {{
                    // Create it if it doesn't exist
                    const form = document.querySelector('form');
                    input = document.createElement('input');
                    input.type = 'hidden';
                    input.name = 'cf-turnstile-response';
                    form.appendChild(input);
                }}
                input.value = '{self.token}';
                console.log('Token injected:', input.value.length, 'characters');
            }}
        """)
        
        # Verify injection
        injected_value = await page.evaluate("""
            () => {
                const input = document.querySelector('input[name="cf-turnstile-response"]');
                return input ? input.value : null;
            }
        """)
        
        if injected_value and len(injected_value) > 0:
            print(f"✅ Token successfully injected! ({len(injected_value)} chars)")
            return True
        else:
            print("❌ Token injection failed!")
            return False
    
    async def run(self):
        """
        Main execution flow.
        """
        url = "https://cd.captchaaiplus.com/turnstile.html"
        
        print("\n" + "="*70)
        print("🚫 TURNSTILE NETWORK INTERCEPTION - TASK 2")
        print("="*70)
        print("\n📋 Objective:")
        print("   1. Block Turnstile scripts from loading")
        print("   2. Capture Turnstile configuration")
        print("   3. Inject pre-solved token")
        print("   4. Submit and verify success WITHOUT Turnstile appearing")
        print("\n" + "="*70 + "\n")
        
        async with async_playwright() as p:
            # Launch browser in visible mode to see the proof
            print("🚀 Launching browser...")
            browser = await p.chromium.launch(
                headless=False,
                slow_mo=100,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                ]
            )
            
            # Create context
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            )
            
            page = await context.new_page()
            
            print("✅ Browser launched\n")
            
            # Set up route interception BEFORE navigating
            print("🛡️  Setting up network interception...")
            await page.route('**/*', self.intercept_route)
            print("✅ Interception active - Turnstile scripts will be blocked!\n")
            
            # Navigate to the page
            print(f"📄 Navigating to {url}...")
            await page.goto(url, wait_until='domcontentloaded', timeout=30000)
            print("✅ Page loaded\n")
            
            # Wait for page to settle
            await asyncio.sleep(2)
            
            # Show blocked requests
            if self.blocked_requests:
                print(f"\n🚫 Blocked {len(self.blocked_requests)} Turnstile request(s):")
                for req in self.blocked_requests:
                    print(f"   - {req}")
                print()
            
            # Capture Turnstile configuration
            config = await self.capture_turnstile_config(page)
            
            # Check if Turnstile widget is visible (it shouldn't be!)
            print("\n🔍 Checking if Turnstile widget loaded...")
            widget_visible = await page.evaluate("""
                () => {
                    const widget = document.querySelector('.cf-turnstile');
                    if (!widget) return false;
                    const iframe = widget.querySelector('iframe');
                    return iframe !== null;
                }
            """)
            
            if widget_visible:
                print("⚠️  WARNING: Turnstile iframe is visible (blocking may have failed)")
            else:
                print("✅ SUCCESS: Turnstile widget did NOT load (no iframe present)!")
                print("   🎯 The CAPTCHA is completely blocked from appearing!\n")
            
            # Inject the token
            injection_success = await self.inject_token(page)
            
            if not injection_success:
                print("\n❌ Cannot proceed without successful token injection")
                await asyncio.sleep(5)
                await browser.close()
                return False
            
            # Wait a moment to show the state
            print("\n⏸️  Pausing 3 seconds so you can see: NO Turnstile widget visible!")
            await asyncio.sleep(3)
            
            # Submit the form
            print("\n🖱️  Clicking submit button...")
            submit_button = await page.query_selector('input[type="submit"]')
            if not submit_button:
                print("❌ Submit button not found!")
                await browser.close()
                return False
            
            await submit_button.click()
            print("✅ Submit button clicked")
            
            # Wait for result
            print("\n⏳ Waiting for verification result...")
            await asyncio.sleep(3)
            
            # Check result
            result_element = await page.query_selector('#result')
            if result_element:
                result_text = await result_element.inner_text()
                print(f"\n{'='*70}")
                print(f"📋 RESULT: {result_text}")
                print(f"{'='*70}\n")
                
                if "Success" in result_text or "Verified" in result_text:
                    print("🎉 SUCCESS! Token accepted without Turnstile loading!")
                    print("\n✅ TASK 2 COMPLETE:")
                    print("   ✓ Blocked Turnstile from loading")
                    print("   ✓ Captured configuration details")
                    print("   ✓ Injected pre-solved token")
                    print("   ✓ Form submitted successfully")
                    print("   ✓ Verified WITHOUT visual CAPTCHA!")
                    success = True
                else:
                    print("❌ Unexpected result - verification may have failed")
                    success = False
            else:
                print("⚠️  No result element found")
                success = False
            
            # Print summary
            print("\n" + "="*70)
            print("📊 CAPTURED CONFIGURATION")
            print("="*70)
            for key, value in self.captured_config.items():
                if value:
                    print(f"{key:12}: {value}")
                else:
                    print(f"{key:12}: (not found)")
            print("="*70 + "\n")
            
            # Keep browser open for 10 seconds to see the result
            print("Browser will stay open for 10 seconds for verification...")
            await asyncio.sleep(10)
            
            await browser.close()
            return success


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Turnstile Network Interception - Task 2')
    parser.add_argument('--token', type=str, help='Pre-solved token (override fresh_token.txt)', default=None)
    args = parser.parse_args()
    
    # Use command line token if provided, otherwise load from fresh_token.txt
    if args.token:
        print("📝 Using token from command line argument")
        token = args.token
    else:
        print("🔍 Looking for fresh token...\n")
        token = load_fresh_token()
        print()
    
    interceptor = TurnstileInterceptor(token=token)
    success = await interceptor.run()
    
    if success:
        print("\n✅ Task completed successfully!")
    else:
        print("\n❌ Task failed - check output above for details")
        print("\n💡 TIP: Run get_fresh_token.py to get a new token if this one expired!")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
