"""
View and open screenshots from crawl findings
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import webbrowser

def view_screenshots():
    # Get base directory
    base_dir = Path(__file__).parent.parent
    screenshots_dir = base_dir / "screenshots"
    
    print("\n" + "="*80)
    print(" " * 25 + "📸 SCREENSHOT VIEWER")
    print("="*80)
    
    # Check if screenshots directory exists
    if not screenshots_dir.exists():
        print("\n⚠️  Screenshots directory not found!")
        print(f"   Expected location: {screenshots_dir}")
        print("\n   Creating directory...")
        screenshots_dir.mkdir(exist_ok=True)
        print("   ✅ Directory created")
        return
    
    # List all screenshot files
    screenshot_files = list(screenshots_dir.glob("**/*.png"))
    
    if not screenshot_files:
        print("\n⚠️  No screenshots found!")
        print(f"\n   Screenshots should be saved to: {screenshots_dir}")
        print("\n   Possible reasons:")
        print("   • MinIO was not running (now using local filesystem fallback)")
        print("   • Recent crawls haven't completed yet")
        print("   • File permissions issue")
        print("\n   💡 TIP: Check crawl logs for screenshot errors")
        print("   The system now saves screenshots locally even without MinIO!")
        return
    
    print(f"\n📊 Found {len(screenshot_files)} screenshots\n")
    print("="*80)
    
    # Sort by modification time (newest first)
    screenshot_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    
    for idx, screenshot in enumerate(screenshot_files, 1):
        stat = screenshot.stat()
        size_kb = stat.st_size / 1024
        modified = stat.st_mtime
        
        from datetime import datetime
        mod_time = datetime.fromtimestamp(modified)
        
        print(f"\n📷 [{idx}] {screenshot.name}")
        print(f"    Size: {size_kb:.1f} KB")
        print(f"    Modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"    Path: {screenshot}")
    
    print("\n" + "="*80)
    
    # Ask user if they want to open screenshots
    print("\n🖼️  OPTIONS:")
    print("   1. Open all screenshots in browser")
    print("   2. Open specific screenshot by number")
    print("   3. Open screenshots folder")
    print("   4. Exit")
    
    try:
        choice = input("\n👉 Enter your choice (1-4): ").strip()
        
        if choice == "1":
            print("\n🌐 Opening all screenshots in default browser...")
            for screenshot in screenshot_files[:10]:  # Limit to first 10
                webbrowser.open(str(screenshot.absolute()))
            print(f"   ✅ Opened {min(len(screenshot_files), 10)} screenshots")
            
        elif choice == "2":
            num = input("   Enter screenshot number: ").strip()
            try:
                idx = int(num) - 1
                if 0 <= idx < len(screenshot_files):
                    print(f"\n🌐 Opening {screenshot_files[idx].name}...")
                    webbrowser.open(str(screenshot_files[idx].absolute()))
                    print("   ✅ Opened")
                else:
                    print("   ❌ Invalid number")
            except ValueError:
                print("   ❌ Please enter a valid number")
                
        elif choice == "3":
            print(f"\n📂 Opening folder: {screenshots_dir}")
            os.startfile(screenshots_dir)  # Windows
            print("   ✅ Folder opened")
            
        elif choice == "4":
            print("\n👋 Exiting...")
            
        else:
            print("\n❌ Invalid choice")
            
    except KeyboardInterrupt:
        print("\n\n👋 Exiting...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    view_screenshots()
