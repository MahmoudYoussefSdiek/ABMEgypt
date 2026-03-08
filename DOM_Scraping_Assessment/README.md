# Task 3: DOM Scraping Assessment

## Overview

This task demonstrates the critical difference between **ALL elements in the DOM** vs. **elements VISIBLE to humans**. This is essential for detecting and bypassing bot protection systems.

## The Challenge

### BLS Spain Visa CAPTCHA

The target page is a CAPTCHA that:

- Shows **9 numbered images** to humans
- Contains **100+ hidden images** in the DOM as decoys
- Displays text instruction (e.g., "Select image number 5")
- Tests if you can distinguish visible from hidden content

### Why This Matters

Bot detection systems use this technique:

- **Naive bots**: Scrape all DOM elements → get 100+ images (FAIL)
- **Smart bots**: Only scrape visible elements → get 9 images (PASS)
- **Human-like behavior**: See only what's rendered on screen

## What the Script Does

### 1. Scrape ALL Images (allimages.json)

- Queries all `<img>` tags in the DOM
- Includes hidden images (display:none, visibility:hidden, etc.)
- Converts to base64 encoding
- Saves to `allimages.json`
- **Expected:** 100+ images

### 2. Scrape ONLY Visible Images (visible_images_only.json)

- Checks each image for true visibility:
  - `isVisible()` check
  - Has bounding box (rendered)
  - CSS display ≠ 'none'
  - CSS visibility ≠ 'hidden'
  - CSS opacity > 0
- Only includes images a human can see
- Saves to `visible_images_only.json`
- **Expected:** Exactly 9 images

### 3. Extract Visible Text

- Finds all text nodes in the DOM
- Filters to only visible text
- Extracts instructions (e.g., "Please select image number X")
- Displays in console

## Installation

```powershell
# Already installed from previous tasks
pip install playwright
playwright install chromium
```

## Usage

```powershell
cd DOM_Scraping_Assessment
python dom_scraper.py
```

## Expected Output

```
======================================================================
🔍 DOM SCRAPING ASSESSMENT - TASK 3
======================================================================

📄 Target URL: https://egypt.blsspainglobal.com/...

📋 Objectives:
   1. Scrape ALL images (including hidden) → allimages.json
   2. Scrape ONLY VISIBLE images → visible_images_only.json
   3. Extract visible text instructions

======================================================================

🚀 Launching browser...
✅ Browser launched

📄 Loading page...
✅ Page loaded

🔍 Scraping ALL images from DOM (including hidden)...
   Found 112 total <img> tags in DOM
✅ Scraped 112 images (ALL in DOM)

👁️  Scraping ONLY VISIBLE images (human perspective)...
✅ Found 9 VISIBLE images

📝 Scraping VISIBLE text instructions...
✅ Found 15 unique visible text elements

💾 Saving results...
✅ Saved ALL images to: allimages.json
   Total images: 112
✅ Saved VISIBLE images to: visible_images_only.json
   Visible images: 9

======================================================================
📝 VISIBLE TEXT INSTRUCTIONS
======================================================================
1. Please select image number
2. 7
3. to continue
... (more text)
======================================================================

======================================================================
📊 SUMMARY
======================================================================
Total images in DOM:     112
Visible images (human):  9
Hidden images (decoys):  103
Visible text elements:   15
======================================================================

✅ Task 3 completed successfully!
```

## Output Files

### allimages.json

```json
[
  {
    "index": 0,
    "src_type": "data_url",
    "alt": "",
    "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
    "has_bounding_box": true
  },
  {
    "index": 1,
    "src_type": "data_url",
    "alt": "hidden-image",
    "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
    "has_bounding_box": false
  },
  ... (112 total images)
]
```

### visible_images_only.json

```json
[
  {
    "index": 1,
    "dom_index": 5,
    "alt": "captcha-1",
    "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
    "position": {
      "x": 100,
      "y": 200,
      "width": 150,
      "height": 150
    },
    "css": {
      "display": "block",
      "visibility": "visible",
      "opacity": "1"
    }
  },
  ... (9 total visible images)
]
```

## Technical Implementation

### Visibility Detection Algorithm

The script uses multiple checks to determine if an image is truly visible:

```javascript
1. Playwright's isVisible() - Basic visibility check
2. Bounding box exists - Element is rendered
3. CSS display !== 'none' - Not hidden by display
4. CSS visibility !== 'hidden' - Not hidden by visibility
5. CSS opacity > 0 - Not transparent
6. Width/height > 0 - Has dimensions
```

### Base64 Encoding

Images are converted to base64 for easy storage:

- Data URLs: Extract base64 from `data:image/png;base64,xxx`
- External URLs: Marked as `[External URL: ...]`

### Text Extraction

Uses TreeWalker to find all text nodes, then:

1. Checks parent element visibility
2. Filters whitespace and duplicates
3. Returns only meaningful visible text

## Key Learnings

### DOM vs. Visual Rendering

| Aspect               | DOM Content       | Visual Rendering           |
| -------------------- | ----------------- | -------------------------- |
| **What it is**       | All HTML elements | What user sees             |
| **Images**           | 100+ images       | 9 images                   |
| **Bot impact**       | Easy to scrape    | Requires visibility checks |
| **Human experience** | Not accessible    | Exactly what's shown       |

### Why Websites Use This

1. **Bot Detection**: Bots that scrape all DOM elements are obvious
2. **CAPTCHA Validation**: Only humans see the real images
3. **Honeypots**: Hidden fields trap bots that fill everything
4. **Analytics**: Track which scrapers are smart vs. naive

## Comparison: Naive vs. Smart Scraping

### Naive Bot (FAILS)

```python
# Just get all images
images = page.query_selector_all('img')
# Returns 112 images (including 103 decoys)
```

### Smart Bot (PASSES)

```python
# Check visibility for each image
for img in images:
    if await img.is_visible():
        # Returns only 9 real images
```

## Use Cases

This technique is essential for:

- **CAPTCHA solving**: Only visible images matter
- **Form automation**: Skip hidden fields (honeypots)
- **Web scraping**: Get human-visible content only
- **Bot detection bypass**: Behave like a human browser

## Files

```
DOM_Scraping_Assessment/
├── dom_scraper.py           # Main scraping script
├── allimages.json           # All images (generated)
├── visible_images_only.json # Visible images only (generated)
└── README.md               # This file
```

## Common Pitfalls

❌ **Scraping all DOM elements**

- Gets decoy/hidden content
- Obvious bot behavior

❌ **Using only simple selectors**

- Doesn't check CSS visibility
- Includes hidden elements

❌ **Ignoring CSS properties**

- display: none
- visibility: hidden
- opacity: 0
- position: absolute with negative coords

✅ **Use comprehensive visibility checks**

- Playwright's isVisible()
- Bounding box validation
- CSS property verification
- Rendered dimensions check

## Next Steps

After running the script:

1. **Compare JSON files**
   - See the difference in image count
   - Notice which images are visible vs. hidden

2. **Analyze the CAPTCHA**
   - Identify the instruction text
   - See which numbered images are shown
   - Understand the challenge structure

3. **Potential Enhancement**
   - Auto-solve the CAPTCHA based on visible text
   - Click the correct numbered image
   - Submit the form

## Related to Previous Tasks

| Task       | Focus                | Key Learning                       |
| ---------- | -------------------- | ---------------------------------- |
| Task 1     | Turnstile Automation | Bypass CAPTCHA with automation     |
| Task 2     | Network Interception | Block scripts, inject tokens       |
| **Task 3** | **DOM Scraping**     | **Distinguish visible vs. hidden** |

All three tasks work together to understand modern bot detection and bypass techniques!

---

**Ready to run!** Execute the script and compare the results between all images vs. visible-only images.
