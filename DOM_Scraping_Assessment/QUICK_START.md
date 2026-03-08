# Quick Start - Task 3

## Run the Script

```powershell
cd DOM_Scraping_Assessment
python dom_scraper.py
```

## What Happens

1. ✅ Browser opens to BLS Spain CAPTCHA page
2. 🔍 Scrapes all 100+ images from DOM
3. 👁️ Identifies only 9 visible images
4. 💾 Saves to JSON files
5. 📝 Displays visible text instructions

## Output Files

After running, you'll have:

- **allimages.json** - All images (100+) including hidden decoys
- **visible_images_only.json** - Only the 9 images you can see

## Expected Results

```
Total images in DOM:     112 images
Visible images (human):  9 images
Hidden images (decoys):  103 images
```

## The Difference

### allimages.json (ALL)

- Contains every `<img>` tag in the HTML
- Includes hidden images (display:none, etc.)
- ~112 images total
- What a **naive bot** would see

### visible_images_only.json (VISIBLE)

- Only images actually rendered on screen
- Exactly 9 images
- What a **human** would see
- What a **smart bot** should see

## Quick Check

Compare the files:

```powershell
# Count all images
(Get-Content allimages.json | ConvertFrom-Json).Count

# Count visible images
(Get-Content visible_images_only.json | ConvertFrom-Json).Count
```

Should show:

- All images: ~112
- Visible: 9

## What You're Learning

✅ **DOM ≠ Visual Display**

- HTML can contain hidden elements
- Websites add decoys to catch bots

✅ **Visibility Checks Are Essential**

- Must check CSS properties
- Must verify rendering
- Human-like scraping behavior

✅ **Bot Detection Technique**

- Sites test if you scrape everything or just visible content
- Smart bots only process visible elements

---

**That's it!** Run the script and examine the two JSON files to see the difference.
