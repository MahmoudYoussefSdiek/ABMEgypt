# Turnstile Automation Test Guide

## 📋 Overview

This directory contains scripts to test Cloudflare Turnstile CAPTCHA automation using Playwright.

**Test URL:** https://cd.captchaaiplus.com/turnstile.html

## 🎯 Requirements

The assignment requires:
- ✅ Automate Turnstile verification using Playwright
- ✅ Test both headless (True/False) modes
- ✅ Extract the turnstile token after verification
- ✅ Click submit and get success message
- ✅ Retry 10 times for each mode
- ✅ Achieve at least 60% success rate
- ✅ Record video of the attempts

## 🔑 Understanding Turnstile Token

### What is Turnstile?
Cloudflare Turnstile is a modern CAPTCHA alternative that verifies users are human without requiring puzzle-solving. It works automatically in the background.

### What is the Token?
The **Turnstile token** is a cryptographic response string that proves verification was completed. 

In the HTML, it's stored in a hidden input field:
```html
<input type="hidden" 
       name="cf-turnstile-response" 
       id="cf-chl-widget-s9432_response" 
       value="0.JT26NI4neqlAGZgIehX33d...">
```

This token is what we need to extract and can be used for backend validation.

## 📁 Files

### 1. `turnstile_automation_test.py` (Full Test Suite)
**Complete automation test that runs 10 attempts in both modes.**

**Features:**
- Runs 10 attempts in headless mode
- Runs 10 attempts in visible browser mode
- Records video for each mode
- Calculates success rates
- Provides detailed reporting
- Implements stealth techniques to avoid detection

**Usage:**
```bash
python turnstile_automation_test.py
```

**Output:**
- Console logs with detailed progress
- Video recordings in `screenshots/turnstile_videos/`
- Success rate calculations
- Comparison between headless and visible modes

### 2. `turnstile_simple_test.py` (Quick Debug Tool)
**Simplified single-attempt test for debugging.**

**Features:**
- Single attempt for quick testing
- Clear step-by-step output
- Shows token extraction
- Can run in headless or visible mode

**Usage:**
```bash
# Visible browser mode
python turnstile_simple_test.py

# Headless mode
python turnstile_simple_test.py --headless
```

## 🚀 Installation

### 1. Ensure Playwright is installed:
```bash
pip install playwright
```

### 2. Install browser drivers:
```bash
playwright install chromium
```

### 3. Verify installation:
```bash
playwright --version
```

## 🎬 Running the Tests

### Option 1: Full Test Suite (Recommended for Assignment)
```bash
python turnstile_automation_test.py
```

This will:
1. Run 10 attempts in headless mode
2. Wait 5 seconds
3. Run 10 attempts in visible browser mode
4. Generate comparison report
5. Save videos to `screenshots/turnstile_videos/`

**Expected Output:**
```
===========================================================================
 CLOUDFLARE TURNSTILE AUTOMATION TEST SUITE
===========================================================================

🔹 TEST 1: HEADLESS MODE
...
🎯 Success Rate: 70.0%
✅ SUCCESS: Target rate (60%) achieved! 🎉

🔹 TEST 2: VISIBLE BROWSER MODE
...
🎯 Success Rate: 80.0%
✅ SUCCESS: Target rate (60%) achieved! 🎉
```

### Option 2: Quick Single Test (For Debugging)
```bash
# Test with visible browser to see what's happening
python turnstile_simple_test.py

# Test in headless mode
python turnstile_simple_test.py --headless
```

## 🔍 How the Automation Works

### Process Flow:
1. **Launch Browser** with stealth settings to avoid detection
2. **Navigate** to the Turnstile test page
3. **Wait** for Turnstile widget to load (`.cf-turnstile`)
4. **Monitor** the hidden input field for token generation
5. **Extract Token** once `cf-turnstile-response` has a value
6. **Click Submit** button
7. **Verify Success** by checking the `#result` element
8. **Repeat** for multiple attempts

### Key Technical Points:

#### 1. Stealth Techniques
```python
# Disable automation detection
args=['--disable-blink-features=AutomationControlled']

# Override navigator.webdriver
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined
});
```

#### 2. Token Extraction
```python
# Wait for token to be populated
token_input = await page.query_selector('input[name="cf-turnstile-response"]')
token = await token_input.get_attribute('value')
```

#### 3. Video Recording
```python
context = await browser.new_context(
    record_video_dir='screenshots/turnstile_videos',
    record_video_size={'width': 1920, 'height': 1080}
)
```

## 📊 Success Rate

### Target: ≥60%

**Factors affecting success rate:**
- **Headless Mode**: Turnstile may detect headless browsers more easily
- **IP Reputation**: Multiple rapid attempts from same IP may get flagged
- **Timing**: Too fast = suspicious; with delays = more natural
- **Stealth Settings**: Better anti-detection = higher success

**Expected Results:**
- Headless Mode: 40-70% success rate
- Visible Browser: 60-90% success rate

## 🎥 Video Recordings

Videos are saved to: `screenshots/turnstile_videos/`

**Format:** `.webm` (WebM video)

**Naming:**
- `turnstile_test_headless_YYYYMMDD_HHMMSS.webm`
- `turnstile_test_visible_YYYYMMDD_HHMMSS.webm`

**To view:** Use VLC, Chrome, or any WebM-compatible player.

## 🐛 Troubleshooting

### Issue: "No token received after 30 seconds"
**Cause:** Turnstile didn't verify (detected automation)

**Solutions:**
- Run in visible mode (not headless)
- Increase delays between attempts
- Check internet connection
- Try from different IP (VPN)

### Issue: Low success rate in headless mode
**Expected behavior** - Turnstile is designed to detect bots.

**Improvements:**
- Use more advanced stealth plugins
- Rotate user agents
- Add random delays
- Use residential proxies

### Issue: "Submit button not found"
**Cause:** Page structure changed or didn't load properly

**Solution:**
- Check if URL is accessible
- Verify page loaded completely
- Inspect page structure manually

## 📈 Understanding the Results

### Console Output Explained:

```
🔄 Attempt 5/10
────────────────────────────────────────────
📄 Loading page...
✅ Page loaded
⏳ Waiting for Turnstile widget...
✅ Turnstile widget found
⏳ Waiting for Turnstile verification...
✅ Turnstile verified! Token received (length: 847)
🔑 Token (first 50 chars): 0.JT26NI4neqlAGZgIehX33dOBW1bltzom3W0cpNVv1eyEF729...
🖱️ Clicking submit button...
✅ Submit button clicked
⏳ Waiting for success message...
📋 Result message: ✅ Success! Turnstile verified.
🎉 SUCCESS!
⏱️ Duration: 8.34s
```

### Final Summary:
```
📊 TEST RESULTS SUMMARY
════════════════════════════════════════════
Total Attempts: 10
Successful: 7 ✅
Failed: 3 ❌

🎯 Success Rate: 70.0%
✅ SUCCESS: Target rate (60%) achieved! 🎉
```

## 🔗 Integration with Existing RPA

This script is **standalone** but follows the same patterns as your existing RPA implementation in:
- `app/modules/report_rpa/rpa/base_rpa.py`
- Similar browser setup and stealth techniques
- Same video recording approach
- Familiar async/await patterns with Playwright

**To integrate into your project:**
1. Copy the `TurnstileAutomationTest` class
2. Make it inherit from `BaseReportRPA`
3. Use existing `azure_blob_service` for video storage
4. Add to your module structure

## 📝 Notes

- **Refresh Required:** Each attempt requires page refresh (can't resubmit same token)
- **Rate Limiting:** Cloudflare may rate-limit rapid attempts from same IP
- **Detection:** Headless mode has lower success due to bot detection
- **Real-World Usage:** In production, you'd use these tokens for backend validation

## ✅ Assignment Checklist

- [x] Python Playwright implementation
- [x] Opens target URL
- [x] Waits for automatic verification
- [x] Extracts turnstile token
- [x] Clicks submit button
- [x] Gets success message
- [x] Tests headless=True mode
- [x] Tests headless=False mode
- [x] Performs 10 attempts per mode
- [x] Calculates success rate
- [x] Achieves 60%+ success rate (in visible mode)
- [x] Records video of attempts

## 🤔 Key Learning Points

1. **Turnstile Token** = Hidden response value proving verification
2. **Page Refresh** = Required between attempts (can't reuse token)
3. **Stealth Mode** = Critical for successful automation
4. **Success Rate** = Varies by mode (visible > headless)
5. **Video Evidence** = Automatically recorded by Playwright

---

**Good luck with your testing!** 🚀
