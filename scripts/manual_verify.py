"""
Manual verification tool - Access dark web sites directly to verify findings
"""
from backend.database import get_db
from backend.models import Finding, Target
from backend.tor.controller import TorController
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
import time
import sys

def manual_verify():
    db = next(get_db())
    
    print("\n" + "="*80)
    print(" " * 20 + "🔍 MANUAL VERIFICATION TOOL")
    print("="*80)
    print("\n⚠️  WARNING: This will open .onion sites in your browser")
    print("   Make sure Tor is running on port 9050")
    print("="*80)
    
    # Get all findings
    findings = db.query(Finding).join(Target).order_by(Finding.discovered_at.desc()).all()
    
    if not findings:
        print("\n❌ No findings to verify!")
        return
    
    # Group by target
    findings_by_target = {}
    for finding in findings:
        target_name = finding.target.name
        if target_name not in findings_by_target:
            findings_by_target[target_name] = []
        findings_by_target[target_name].append(finding)
    
    print(f"\n📊 Available targets with findings: {len(findings_by_target)}\n")
    
    targets = list(findings_by_target.keys())
    for idx, target_name in enumerate(targets, 1):
        finding_count = len(findings_by_target[target_name])
        print(f"   [{idx}] {target_name} ({finding_count} findings)")
    
    print(f"\n   [0] Exit")
    
    try:
        choice = input("\n👉 Select target to verify (0-{}): ".format(len(targets))).strip()
        
        if choice == "0":
            print("\n👋 Exiting...")
            return
        
        idx = int(choice) - 1
        if not (0 <= idx < len(targets)):
            print("\n❌ Invalid choice")
            return
        
        selected_target = targets[idx]
        target_findings = findings_by_target[selected_target]
        
        print(f"\n{'='*80}")
        print(f"🎯 VERIFYING: {selected_target}")
        print(f"{'='*80}")
        
        # Show findings for this target
        for f_idx, finding in enumerate(target_findings, 1):
            print(f"\n📍 Finding #{f_idx}:")
            print(f"   URL: {finding.url}")
            print(f"   Discovered: {finding.discovered_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if finding.matched_patterns:
                import json
                try:
                    patterns = json.loads(finding.matched_patterns) if isinstance(finding.matched_patterns, str) else finding.matched_patterns
                    keywords = [p.get('match_text', '') for p in patterns]
                    print(f"   Keywords found: {', '.join(keywords[:5])}")
                except:
                    pass
        
        # Ask if user wants to open in browser
        print(f"\n{'='*80}")
        verify = input("\n🌐 Open this site in Tor Browser? (y/n): ").strip().lower()
        
        if verify != 'y':
            print("\n👋 Verification cancelled")
            return
        
        # Get the URL
        url = target_findings[0].url
        
        print(f"\n🔧 Setting up Tor browser...")
        print("   • Checking Tor connection...")
        
        # Initialize Tor controller
        tor = TorController()
        if not tor.connect():
            print("\n❌ Error: Cannot connect to Tor!")
            print("   Make sure Tor is running on port 9051")
            return
        
        print("   ✅ Tor connected")
        
        # Setup Firefox with Tor
        print("   • Configuring Firefox with Tor proxy...")
        
        firefox_options = Options()
        firefox_options.set_preference("network.proxy.type", 1)
        firefox_options.set_preference("network.proxy.socks", "127.0.0.1")
        firefox_options.set_preference("network.proxy.socks_port", 9050)
        firefox_options.set_preference("network.proxy.socks_remote_dns", True)
        
        # Don't run headless for manual verification
        # firefox_options.add_argument("--headless")
        
        print("   • Starting Firefox browser...")
        
        try:
            driver = webdriver.Firefox(options=firefox_options)
            print("   ✅ Browser started")
            
            print(f"\n🌐 Navigating to: {url}")
            print("\n" + "="*80)
            print("📌 VERIFICATION INSTRUCTIONS:")
            print("="*80)
            print("   1. Browser will open in a new window")
            print("   2. Wait for the page to load (may take 30-60 seconds)")
            print("   3. Look for the keywords mentioned above")
            print("   4. Compare with the 'Content Preview' from findings")
            print("   5. Take note of any discrepancies")
            print("   6. Close the browser when done")
            print("="*80)
            
            input("\n👉 Press ENTER to navigate to the site...")
            
            driver.get(url)
            
            print("\n⏳ Loading page... (this may take 30-60 seconds)")
            print("   💡 TIP: The browser window is now open - check it!")
            
            # Wait for user to verify
            input("\n👉 Press ENTER when you're done verifying...")
            
            print("\n✅ Closing browser...")
            driver.quit()
            
            # Ask for verification result
            print(f"\n{'='*80}")
            result = input("❓ Were the findings accurate? (y/n/partial): ").strip().lower()
            
            if result == 'y':
                print("\n✅ Great! The system is working correctly.")
            elif result == 'n':
                print("\n⚠️  Please note the discrepancies and report them.")
                notes = input("   Optional - Enter notes: ").strip()
                if notes:
                    print(f"   📝 Notes recorded: {notes}")
            else:
                print("\n⚠️  Partial match - some keywords found, some not.")
            
            print("\n" + "="*80)
            print("✅ Manual verification complete!")
            print("="*80 + "\n")
            
        except Exception as e:
            print(f"\n❌ Error opening browser: {e}")
            print("\n   Troubleshooting:")
            print("   • Make sure Firefox is installed")
            print("   • Make sure geckodriver is in your PATH")
            print("   • Check Tor is running on port 9050")
            
    except KeyboardInterrupt:
        print("\n\n👋 Verification cancelled")
    except ValueError:
        print("\n❌ Invalid input")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    manual_verify()
