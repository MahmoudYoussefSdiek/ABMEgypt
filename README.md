# Automation & CAPTCHA Assessment Project

This project contains multiple automation and CAPTCHA bypass assessments demonstrating various techniques for bot detection evasion, network interception, and DOM scraping.

## 📁 Project Structure

```
ABMEgypt/
├── Automation_Stealth_Assessment/     # Task 1: Cloudflare Turnstile CAPTCHA automation
├── Network_Interception_Task/         # Task 2: Network interception with token injection
├── DOM_Scraping_Assessment/           # Task 3: DOM scraping vs visible element detection
├── requirements.txt                    # Python dependencies
├── venv/                              # Virtual environment (not in git)
└── README.md                          # This file
```

> **📖 Note**: Each folder contains its own detailed README files, QUICK_START guides, and documentation. See the folder-specific documentation for detailed usage instructions.

---

## 🚀 Quick Start

### 1. Prerequisites

- **Python 3.10+** (Recommended: Python 3.10.0)
- **Windows OS** (scripts are optimized for Windows/PowerShell)
- **Git** (for cloning and version control)

### 2. Initial Setup

#### Clone the Repository

```bash
git clone <repository-url>
cd ABMEgypt
```

#### Create Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment (PowerShell)
.\venv\Scripts\Activate.ps1

# Or activate in CMD
.\venv\Scripts\activate.bat
```

#### Install Dependencies

```powershell
# Install all required packages
pip install -r requirements.txt

# Install Playwright browsers (required for automation tasks)
playwright install chromium
```

### 3. Verify Installation

```powershell
# Activate venv if not already activated
.\venv\Scripts\Activate.ps1

# Check installed packages
pip list

# Test Playwright installation
python -c "from playwright.sync_api import sync_playwright; print('Playwright OK')"
```

---

## 📂 Task Folders Overview

### **Task 1: Automation_Stealth_Assessment/**

Cloudflare Turnstile CAPTCHA automation with stealth techniques.

**Key Files:**

- `turnstile_automation_test.py` - Main automation script (10 visible mode attempts)
- `get_fresh_token.py` - Token generation without submission
- `TURNSTILE_TEST_README.md` - Complete documentation
- `PRODUCTION_HEADLESS_GUIDE.md` - Headless mode guide

**Quick Run:**

```powershell
cd Automation_Stealth_Assessment
python turnstile_automation_test.py
```

📖 **See folder README for detailed instructions**

---

### **Task 2: Network_Interception_Task/**

Network interception to block Turnstile CDN and inject pre-solved tokens.

**Key Files:**

- `turnstile_interception.py` - Main interception script
- `README.md` - Complete documentation
- `QUICK_START.md` - Quick start guide
- `WORKFLOW.md` - Step-by-step workflow

**Quick Run:**

```powershell
# Step 1: Get fresh token (in Automation_Stealth_Assessment/)
cd Automation_Stealth_Assessment
python get_fresh_token.py

# Step 2: Run interception (in Network_Interception_Task/)
cd ..\Network_Interception_Task
python turnstile_interception.py
```

📖 **See folder README for automated workflow**

---

### **Task 3: DOM_Scraping_Assessment/**

DOM scraping demonstrating difference between all DOM elements vs. visible elements (human perspective).

**Key Files:**

- `dom_scraper.py` - Main scraping script
- `README.md` - Complete documentation
- `QUICK_START.md` - Quick start guide

**Quick Run:**

```powershell
cd DOM_Scraping_Assessment
python dom_scraper.py
```

**Outputs:**

- `allimages.json` - All 54 DOM images (including hidden decoys)
- `visible_images_only.json` - Only 9 truly visible images
- Console output showing CAPTCHA instruction and target number

📖 **See folder README for detailed explanation**

---

## 🔧 Common Commands

### Virtual Environment Management

```powershell
# Activate venv (PowerShell)
.\venv\Scripts\Activate.ps1

# Deactivate venv
deactivate

# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

### Package Management

```powershell
# Update requirements.txt after installing new packages
pip freeze > requirements.txt

# Install a specific package
pip install package-name

# Upgrade a package
pip install --upgrade package-name
```

### Playwright Browser Management

```powershell
# Install all browsers
playwright install

# Install specific browser
playwright install chromium

# Check Playwright version
playwright --version
```

---

## 📋 Dependencies

### Core Dependencies:

- **playwright** (1.58.0) - Browser automation framework
- **playwright-stealth** (2.0.2) - Stealth plugin for Playwright
- **selenium** (4.41.0) - Alternative automation framework
- **undetected-chromedriver** (3.5.5) - Undetected Chrome driver
- **requests** (2.32.5) - HTTP library

### Full dependency list in `requirements.txt`

---

## 🗂️ Folder-Specific Documentation

Each task folder contains comprehensive documentation:

### Automation_Stealth_Assessment/

- `TURNSTILE_TEST_README.md` - Main documentation
- `PRODUCTION_HEADLESS_GUIDE.md` - Headless mode setup
- `CURRENT_STATE.md` - Current implementation status
- `TURNSTILE_FINDINGS.md` - Research findings

### Network_Interception_Task/

- `README.md` - Complete documentation
- `QUICK_START.md` - Quick start guide
- `WORKFLOW.md` - Automated workflow

### DOM_Scraping_Assessment/

- `README.md` - Complete documentation
- `QUICK_START.md` - Quick start guide

---

## 🎯 Key Features

### ✅ Task 1: CAPTCHA Automation

- Visible mode automation (90%+ success with manual checkbox)
- Playwright with stealth techniques
- Token extraction and display
- Fresh token generation for Task 2

### ✅ Task 2: Network Interception

- Automated token management workflow
- Blocks Turnstile CDN scripts
- Injects pre-solved tokens
- Form submission with verification

### ✅ Task 3: DOM Scraping

- Distinguishes DOM elements from visible elements
- Z-index and stacking detection
- CAPTCHA instruction extraction
- Image visibility verification

---

## ⚠️ Known Issues & Limitations

### Task 1:

- **Headless mode**: 0% success (Cloudflare detects all automation)
- **Checkbox fallback**: Shadow DOM prevents programmatic access
- **Token lifetime**: 5-10 minutes (must use quickly)

### Task 2:

- Requires fresh token from Task 1 (use `get_fresh_token.py`)
- Token must be used within 5-10 minutes

### Task 3:

- CAPTCHA numbers change on each page load (randomized)
- Browser must stay open for verification

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'playwright'"

```powershell
# Make sure venv is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### "Playwright executable doesn't exist"

```powershell
playwright install chromium
```

### "token-or-duplicate" error in Task 2

```powershell
# Generate a fresh token
cd Automation_Stealth_Assessment
python get_fresh_token.py

# Then run interception immediately
cd ..\Network_Interception_Task
python turnstile_interception.py
```

### Browser doesn't launch

```powershell
# Check Playwright installation
playwright install --force chromium
```

---

## 📞 Support

For detailed information about each task:

1. Navigate to the specific task folder
2. Read the folder's README.md and documentation files
3. Check QUICK_START.md for step-by-step instructions

---

## 📝 Notes

- All scripts are configured for **Windows/PowerShell**
- Virtual environment (`venv/`) is excluded from git (`.gitignore`)
- Screenshots and logs are also excluded from version control
- Each task can be run independently

---

## 🔐 Security Notice

This project is for **educational and assessment purposes only**. The techniques demonstrated should only be used:

- For testing your own systems
- With proper authorization
- In compliance with applicable laws and terms of service

---

**Last Updated**: March 8, 2026
