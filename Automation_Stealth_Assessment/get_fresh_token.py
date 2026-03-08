"""
Get a Fresh Token for Task 2
=============================
Gets one Turnstile token without submitting it (so it stays valid).
Automatically saves it to fresh_token.txt for Task 2 to use.

Usage:
    python get_fresh_token.py

This will:
1. Open the page
2. Wait for Turnstile to verify
3. Display the token
4. Save to fresh_token.txt (overwrites old token)
5. NOT submit (so token stays unused)
6. Task 2 will automatically use this token!
"""

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright


async def get_fresh_token():
    """Get a fresh token without submitting."""
    url = "https://cd.captchaaiplus.com/turnstile.html"
    
    print("\n" + "="*70)
    print("🔑 GETTING FRESH TOKEN FOR TASK 2")
    print("="*70)
    print("\n⚠️  IMPORTANT: This token will NOT be submitted")
    print("   So it remains valid for use in Task 2!\n")
    print("="*70 + "\n")
    
    async with async_playwright() as p:
        # Launch browser
        print("🚀 Launching browser...")
        browser = await p.chromium.launch(
            headless=False,
            slow_mo=100,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        )
        
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        page = await context.new_page()
        page.set_default_timeout(60000)
        
        # Navigate
        print(f"📄 Loading {url}...")
        await page.goto(url, wait_until='domcontentloaded', timeout=30000)
        print("✅ Page loaded\n")
        
        await asyncio.sleep(2)
        
        # Wait for widget
        print("⏳ Waiting for Turnstile widget...")
        await page.wait_for_selector('.cf-turnstile', timeout=10000)
        print("✅ Widget found\n")
        
        # Wait for token
        print("⏳ Waiting for verification (max 60s)...")
        print("💡 If checkbox appears, please click it manually\n")
        
        token = None
        for i in range(60):
            token_input = await page.query_selector('input[name="cf-turnstile-response"]')
            if token_input:
                token = await token_input.get_attribute('value')
                if token and len(token) > 0:
                    print(f"✅ Token received! (length: {len(token)})\n")
                    break
            
            await asyncio.sleep(1)
            if (i + 1) % 10 == 0:
                print(f"   Still waiting... ({i + 1}s)")
        
        if not token:
            print("❌ Failed to get token (timeout)")
            await browser.close()
            return None
        
        # Save token to file
        token_file = Path(__file__).parent / "fresh_token.txt"
        token_file.write_text(token, encoding='utf-8')
        
        # Display token
        print("="*70)
        print("🔑 FRESH TOKEN (UNUSED - VALID FOR TASK 2)")
        print("="*70)
        print(token)
        print("="*70 + "\n")
        
        print(f"💾 Token saved to: {token_file}")
        print("✅ Task 2 will automatically use this token!\n")
        
        print("📋 NEXT STEPS:")
        print("1. Run Task 2 immediately: python .\\Network_Interception_Task\\turnstile_interception.py")
        print("2. Task 2 will automatically read this fresh token")
        print("3. Do this QUICKLY (token expires in 5-10 minutes!)\n")
        
        print("⏸️  Browser will stay open for 10 seconds...")
        print("   ⚠️  DO NOT CLICK SUBMIT - it will invalidate the token!\n")
        
        await asyncio.sleep(10)
        
        await browser.close()
        return token


if __name__ == '__main__':
    try:
        asyncio.run(get_fresh_token())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
