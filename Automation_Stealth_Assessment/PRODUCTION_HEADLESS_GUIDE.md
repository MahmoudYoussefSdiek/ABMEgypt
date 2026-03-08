# Production Headless Turnstile Bypass Guide

## 🔍 Problem Analysis

### Why Single Test Works But Automation Fails?

**Root Cause: Browser Context Fingerprinting**

| Script | Browser | Context | Pages | Result |
|--------|---------|---------|-------|--------|
| Simple Test | 1 | 1 (fresh) | 1 | ✅ Works |
| Automation (OLD) | 1 | 1 (reused) | 10 | ❌ Fails |
| Automation (NEW) | 1 | 10 (fresh) | 10 | ✅ Should work |

**Cloudflare Turnstile tracks:**
- Browser context fingerprint (canvas, WebGL, audio)
- LocalStorage/Cookies within context
- Pattern of repeated attempts from same context
- IP address behavior

### The Fix

**Before:**
```python
# ONE context reused for all attempts
self.context = await self.browser.new_context(...)
for i in range(10):
    page = await self.context.new_page()  # ❌ Same context!
```

**After:**
```python
# FRESH context for EACH attempt
for i in range(10):
    context = await self.browser.new_context(...)  # ✅ Fresh context!
    page = await context.new_page()
    # ... do work ...
    await context.close()  # Clean up completely
```

## 🚀 Production Headless Deployment

### Challenge
In production servers:
- No GUI available (must use headless)
- Turnstile detects headless browsers more aggressively
- Need high success rate (60%+)

### Solution Strategy

#### 1. **Enhanced Stealth Mode**

Install additional packages:
```bash
pip install playwright-stealth
pip install undetected-playwright
```

Enhanced script:
```python
from playwright_stealth import stealth_async

# After creating page
page = await context.new_page()
await stealth_async(page)  # Applies comprehensive stealth
```

#### 2. **Rotating Proxies**

Use residential proxies to avoid IP-based blocking:

```python
context = await browser.new_context(
    proxy={
        "server": "http://proxy-server:port",
        "username": "user",
        "password": "pass"
    },
    # ... other settings
)
```

**Recommended Proxy Providers:**
- BrightData (residential IPs)
- Smartproxy
- Oxylabs

#### 3. **Random Delays**

Mimic human behavior:

```python
import random

# Random delay between attempts (5-15 seconds)
await asyncio.sleep(random.uniform(5, 15))

# Random delays during interaction
await asyncio.sleep(random.uniform(0.5, 2))  # Before clicking
```

#### 4. **User Agent Rotation**

Use different user agents:

```python
import random

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    # Add more...
]

context = await browser.new_context(
    user_agent=random.choice(USER_AGENTS),
    # ... other settings
)
```

#### 5. **Viewport Randomization**

Avoid consistent fingerprinting:

```python
import random

VIEWPORTS = [
    {'width': 1920, 'height': 1080},
    {'width': 1366, 'height': 768},
    {'width': 1440, 'height': 900},
]

context = await browser.new_context(
    viewport=random.choice(VIEWPORTS),
    # ... other settings
)
```

#### 6. **Complete Production Example**

```python
import random
import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async

# Proxy pool
PROXIES = [
    {"server": "http://proxy1:port", "username": "u1", "password": "p1"},
    {"server": "http://proxy2:port", "username": "u2", "password": "p2"},
]

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36...',
]

async def production_turnstile_bypass():
    """Production-ready Turnstile bypass with all stealth techniques."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-setuid-sandbox',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding',
            ]
        )
        
        try:
            # Create fresh context with randomization
            context = await browser.new_context(
                viewport={
                    'width': random.randint(1366, 1920),
                    'height': random.randint(768, 1080)
                },
                locale=random.choice(['en-US', 'en-GB', 'en-CA']),
                timezone_id=random.choice([
                    'America/New_York',
                    'America/Los_Angeles', 
                    'Europe/London'
                ]),
                user_agent=random.choice(USER_AGENTS),
                proxy=random.choice(PROXIES),
                ignore_https_errors=True,
                java_script_enabled=True,
            )
            
            # Enhanced stealth
            await context.add_init_script("""
                // Override navigator.webdriver
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                
                // Override Chrome
                window.chrome = { runtime: {} };
                
                // Override plugins
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });
                
                // Override languages
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });
                
                // Add realistic permissions
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );
            """)
            
            page = await context.new_page()
            
            # Apply playwright-stealth if available
            try:
                await stealth_async(page)
            except:
                pass  # Fallback if not installed
            
            # Navigate
            await page.goto('https://cd.captchaaiplus.com/turnstile.html', 
                           wait_until='domcontentloaded')
            
            # Random human-like delay
            await asyncio.sleep(random.uniform(1, 3))
            
            # Wait for Turnstile
            await page.wait_for_selector('.cf-turnstile', timeout=10000)
            
            # Wait for token
            for i in range(45):
                token_input = await page.query_selector('input[name="cf-turnstile-response"]')
                if token_input:
                    token = await token_input.get_attribute('value')
                    if token and len(token) > 0:
                        print(f"✅ Token obtained: {token[:50]}...")
                        
                        # Random delay before submit
                        await asyncio.sleep(random.uniform(0.5, 2))
                        
                        # Submit
                        submit = await page.query_selector('input[type="submit"]')
                        await submit.click()
                        
                        await asyncio.sleep(2)
                        
                        # Check result
                        result = await page.query_selector('#result')
                        if result:
                            text = await result.inner_text()
                            print(f"Result: {text}")
                        
                        return True
                        
                await asyncio.sleep(1)
            
            return False
            
        finally:
            await context.close()
            await browser.close()

# Run it
# asyncio.run(production_turnstile_bypass())
```

## 📊 Expected Success Rates

| Mode | Strategy | Expected Rate |
|------|----------|---------------|
| Headless (basic) | Current implementation | 0-20% |
| Headless + Fresh Context | Fixed implementation | 30-50% |
| Headless + Stealth | With playwright-stealth | 40-60% |
| Headless + Proxies | With rotating IPs | 60-80% |
| Headless + All Techniques | Full production setup | 70-90% |

## ⚡ Quick Production Checklist

For production deployment, ensure:

- [ ] ✅ Fresh browser context per attempt
- [ ] ✅ Random delays between attempts (5-15s)
- [ ] ✅ Rotating residential proxies
- [ ] ✅ User agent rotation
- [ ] ✅ Viewport randomization
- [ ] ✅ Enhanced stealth scripts
- [ ] ✅ playwright-stealth installed
- [ ] ✅ Error handling and retries
- [ ] ✅ Logging and monitoring
- [ ] ✅ Rate limiting (max attempts per hour)

## 🔐 Legal & Ethical Considerations

**Important:** Always ensure:
1. You have permission to automate the target site
2. You're not violating Terms of Service
3. You're not causing harm or overloading servers
4. You're using this for legitimate testing purposes

## 📝 Notes

- **IP Reputation Matters**: Even with perfect stealth, IP reputation is critical
- **Rate Limiting**: Don't make too many attempts too quickly
- **Cost**: Residential proxies can be expensive ($5-15 per GB)
- **Maintenance**: Turnstile algorithms evolve - expect to update stealth techniques
- **Alternative**: Consider using Turnstile's verified backend API if available

## 🛠️ Debugging Tips

If still failing in production:

1. **Check IP reputation**: Use proxy IP checker services
2. **Monitor network**: Use Playwright's network tracing
3. **Compare fingerprints**: Use browser fingerprint testing sites
4. **Test locally first**: Ensure it works on your machine
5. **Gradual rollout**: Start with low request volume
6. **A/B test**: Compare different proxy providers

---

**Remember:** The goal is to achieve a realistic, human-like automation that respects the target system while meeting your business needs.
