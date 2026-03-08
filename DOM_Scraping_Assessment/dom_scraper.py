"""
DOM Scraping Assessment - Task 3
=================================
Scrapes images and text from a CAPTCHA page, demonstrating the difference
between ALL DOM elements vs. VISIBLE elements (human perspective).

Requirements:
- Python 3.9+
- playwright library

Installation:
    pip install playwright
    playwright install chromium

Usage:
    python dom_scraper.py

Outputs:
- allimages.json: ALL images in DOM (54) as base64
- visible_images_only.json: Only VISIBLE images (9) as base64
- Console output showing the visible CAPTCHA instruction and target number
"""

import asyncio
import json
import base64
from pathlib import Path
from playwright.async_api import async_playwright


class DOMScraper:
    """
    Scrapes images and text from DOM, distinguishing between
    all elements vs. only visible elements.
    """
    
    def __init__(self, url: str):
        """
        Initialize the scraper.
        
        Args:
            url: Target URL to scrape
        """
        self.url = url
        self.all_images = []
        self.visible_images = []
        self.visible_text = None  # Will be a dict with instruction and target_number
    
    async def scrape_all_images(self, page):
        """
        Scrape ALL images in the DOM (including hidden ones).
        
        Args:
            page: Playwright page object
            
        Returns:
            List of dicts with image data
        """
        print("\n🔍 Scraping ALL images from DOM (including hidden)...")
        
        # Get all img elements in the DOM
        images = await page.query_selector_all('img')
        print(f"   Found {len(images)} total <img> tags in DOM")
        
        all_images_data = []
        
        for i, img in enumerate(images):
            try:
                # Get image source
                src = await img.get_attribute('src')
                alt = await img.get_attribute('alt') or ''
                
                if not src:
                    continue
                
                # Get image as base64
                # If it's a data URL, extract the base64 part
                if src.startswith('data:'):
                    # Extract base64 from data URL
                    base64_data = src.split(',')[1] if ',' in src else src
                else:
                    # For regular URLs, we'll mark them
                    base64_data = f"[External URL: {src}]"
                
                # Check if element is in viewport (for debugging)
                bounding_box = await img.bounding_box()
                
                image_data = {
                    'index': i,
                    'src': src,  # Add src URL
                    'src_type': 'data_url' if src.startswith('data:') else 'external_url',
                    'alt': alt,
                    'base64': base64_data,
                    'has_bounding_box': bounding_box is not None
                }
                
                all_images_data.append(image_data)
                
            except Exception as e:
                print(f"   ⚠️  Error processing image {i}: {e}")
                continue
        
        print(f"✅ Scraped {len(all_images_data)} images (ALL in DOM)")
        return all_images_data
    
    async def scrape_visible_images(self, page):
        """
        Scrape ONLY VISIBLE images (what a human can see).
        Uses elementFromPoint to check which image is actually on top at each position.
        
        Args:
            page: Playwright page object
            
        Returns:
            List of dicts with visible image data
        """
        print("\n👁️  Scraping ONLY VISIBLE images (human perspective)...")
        
        # Get all img elements
        images = await page.query_selector_all('img')
        
        visible_images_data = []
        checked_positions = set()  # Track positions we've already checked
        
        for i, img in enumerate(images):
            try:
                # Check if image is visible
                is_visible = await img.is_visible()
                
                if not is_visible:
                    continue
                
                # Get bounding box
                bounding_box = await img.bounding_box()
                if not bounding_box:
                    continue
                
                # Get computed style to check for visibility/opacity
                opacity = await img.evaluate("""
                    (element) => {
                        const style = window.getComputedStyle(element);
                        return {
                            display: style.display,
                            visibility: style.visibility,
                            opacity: style.opacity
                        };
                    }
                """)
                
                # Skip if hidden by CSS
                if (opacity['display'] == 'none' or 
                    opacity['visibility'] == 'hidden' or 
                    float(opacity['opacity']) == 0):
                    continue
                
                # Calculate center point of the image
                center_x = bounding_box['x'] + (bounding_box['width'] / 2)
                center_y = bounding_box['y'] + (bounding_box['height'] / 2)
                
                # Round to avoid floating point issues
                position_key = f"{int(center_x)},{int(center_y)}"
                
                # Check if we've already processed an image at this position
                if position_key in checked_positions:
                    continue
                
                # Use elementFromPoint to check if THIS image is actually on top
                is_top_element = await page.evaluate("""
                    ([x, y, element]) => {
                        const topElement = document.elementFromPoint(x, y);
                        // Check if the top element is this image or a child/parent of it
                        return topElement === element || 
                               element.contains(topElement) || 
                               topElement.contains(element);
                    }
                """, [center_x, center_y, img])
                
                if not is_top_element:
                    continue  # This image is hidden behind another element
                
                # Mark this position as checked
                checked_positions.add(position_key)
                
                # Get image data
                src = await img.get_attribute('src')
                alt = await img.get_attribute('alt') or ''
                
                if not src:
                    continue
                
                # Get image as base64
                if src.startswith('data:'):
                    base64_data = src.split(',')[1] if ',' in src else src
                else:
                    base64_data = f"[External URL: {src}]"
                
                image_data = {
                    'index': len(visible_images_data) + 1,
                    'dom_index': i,
                    'src': src,  # Add src URL for verification
                    'alt': alt,
                    'base64': base64_data,
                    'position': {
                        'x': bounding_box['x'],
                        'y': bounding_box['y'],
                        'width': bounding_box['width'],
                        'height': bounding_box['height']
                    },
                    'css': opacity
                }
                
                visible_images_data.append(image_data)
                
            except Exception as e:
                print(f"   ⚠️  Error checking visibility for image {i}: {e}")
                continue
        
        print(f"✅ Found {len(visible_images_data)} VISIBLE images (after removing stacked duplicates)")
        return visible_images_data
    
    async def scrape_visible_text(self, page):
        """
        Scrape visible CAPTCHA instruction (the actual number to select).
        
        Args:
            page: Playwright page object
            
        Returns:
            Dict with instruction text and extracted number
        """
        print("\n📝 Scraping VISIBLE CAPTCHA instruction...")
        
        # Find the visible instruction div using the same technique as images
        visible_instruction = await page.evaluate("""
            () => {
                // Find all divs with class 'box-label' that contain instruction text
                const allInstructionDivs = Array.from(document.querySelectorAll('div.box-label'));
                
                // Function to check if element is truly visible
                function isVisible(element) {
                    const style = window.getComputedStyle(element);
                    const rect = element.getBoundingClientRect();
                    
                    return (
                        style.display !== 'none' &&
                        style.visibility !== 'hidden' &&
                        parseFloat(style.opacity) > 0 &&
                        rect.width > 0 &&
                        rect.height > 0
                    );
                }
                
                // Find the visible one
                for (const div of allInstructionDivs) {
                    const text = div.textContent.trim();
                    
                    // Check if it contains the instruction pattern
                    if (text.includes('Please select all boxes with number')) {
                        // Check if this div is actually visible
                        if (isVisible(div)) {
                            // Double-check using elementFromPoint
                            const rect = div.getBoundingClientRect();
                            const centerX = rect.left + (rect.width / 2);
                            const centerY = rect.top + (rect.height / 2);
                            const topElement = document.elementFromPoint(centerX, centerY);
                            
                            // Check if this div is the top element or contains it
                            if (topElement === div || div.contains(topElement) || topElement.contains(div)) {
                                return text;
                            }
                        }
                    }
                }
                
                return null;
            }
        """)
        
        if not visible_instruction:
            print("⚠️  No visible instruction found!")
            return None
        
        # Extract the number from the instruction text using regex
        import re
        match = re.search(r'number\s+(\d+)', visible_instruction)
        
        if match:
            target_number = match.group(1)
            print(f"✅ Found visible instruction: '{visible_instruction}'")
            print(f"🎯 Target number to select: {target_number}")
            
            return {
                'instruction': visible_instruction,
                'target_number': target_number
            }
        else:
            print(f"⚠️  Could not extract number from: '{visible_instruction}'")
            return {
                'instruction': visible_instruction,
                'target_number': None
            }
    
    async def run(self):
        """
        Main execution flow.
        """
        print("\n" + "="*70)
        print("🔍 DOM SCRAPING ASSESSMENT - TASK 3")
        print("="*70)
        print(f"\n📄 Target URL: {self.url}")
        print("\n📋 Objectives:")
        print("   1. Scrape ALL images (including hidden) → allimages.json")
        print("   2. Scrape ONLY VISIBLE images → visible_images_only.json")
        print("   3. Extract CAPTCHA instruction and target number")
        print("\n" + "="*70)
        
        async with async_playwright() as p:
            # Launch browser
            print("\n🚀 Launching browser...")
            browser = await p.chromium.launch(
                headless=False,  # Visible mode to see what we're scraping
                slow_mo=50
            )
            
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 720}
            )
            
            page = await context.new_page()
            
            print("✅ Browser launched\n")
            
            # Navigate to the page
            print(f"📄 Loading page...")
            await page.goto(self.url, wait_until='networkidle', timeout=30000)
            print("✅ Page loaded")
            
            # Wait for page to render
            await asyncio.sleep(2)
            
            # Scrape all images
            self.all_images = await self.scrape_all_images(page)
            
            # Scrape only visible images
            self.visible_images = await self.scrape_visible_images(page)
            
            # Scrape visible text
            self.visible_text = await self.scrape_visible_text(page)
            
            # Save results
            print("\n💾 Saving results...")
            
            # Save all images
            output_dir = Path(__file__).parent
            all_images_file = output_dir / "allimages.json"
            with open(all_images_file, 'w', encoding='utf-8') as f:
                json.dump(self.all_images, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved ALL images to: {all_images_file}")
            print(f"   Total images: {len(self.all_images)}")
            
            # Save visible images only
            visible_images_file = output_dir / "visible_images_only.json"
            with open(visible_images_file, 'w', encoding='utf-8') as f:
                json.dump(self.visible_images, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved VISIBLE images to: {visible_images_file}")
            print(f"   Visible images: {len(self.visible_images)}")
            
            # Display visible images info
            print("\n" + "="*70)
            print("🖼️  VISIBLE IMAGES (for manual verification)")
            print("="*70)
            for img in self.visible_images:
                src_preview = img['src'][:80] + '...' if len(img['src']) > 80 else img['src']
                print(f"Image {img['index']}: Position({img['position']['x']}, {img['position']['y']})")
                print(f"  Source: {src_preview}")
            print("="*70)
            
            # Display visible text instruction
            print("\n" + "="*70)
            print("📝 VISIBLE CAPTCHA INSTRUCTION")
            print("="*70)
            if self.visible_text:
                print(f"Instruction: {self.visible_text['instruction']}")
                print(f"Target Number: {self.visible_text['target_number']}")
            else:
                print("⚠️  No visible instruction found!")
            print("="*70)
            
            # Summary
            print("\n" + "="*70)
            print("📊 SUMMARY")
            print("="*70)
            print(f"Total images in DOM:     {len(self.all_images)}")
            print(f"Visible images (human):  {len(self.visible_images)}")
            print(f"Hidden images (decoys):  {len(self.all_images) - len(self.visible_images)}")
            if self.visible_text:
                print(f"CAPTCHA Target Number:   {self.visible_text['target_number']}")
            print("="*70)
            
            # Keep browser open for verification
            print("\n⏸️  Browser will stay open for 10 seconds for verification...")
            await asyncio.sleep(10)
            
            await browser.close()
            
            return True


async def main():
    """Main entry point."""
    
    # BLS Spain visa CAPTCHA URL
    url = "https://egypt.blsspainglobal.com/Global/CaptchaPublic/GenerateCaptcha?data=4CDiA9odF2%2b%2bsWCkAU8htqZkgDyUa5SR6waINtJfg1ThGb6rPIIpxNjefP9UkAaSp%2fGsNNuJJi5Zt1nbVACkDRusgqfb418%2bScFkcoa1F0I%3d"
    
    scraper = DOMScraper(url)
    success = await scraper.run()
    
    if success:
        print("\n✅ Task 3 completed successfully!")
        print("\n📂 Output files:")
        print("   - allimages.json: All images including hidden")
        print("   - visible_images_only.json: Only the 9 visible images")
    else:
        print("\n❌ Task failed - check output above for details")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
