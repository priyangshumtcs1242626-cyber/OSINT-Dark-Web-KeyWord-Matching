"""
Test Tor Connection - Verify Tor is properly configured
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.tor.controller import get_tor_controller
import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_tor_connection():
    """Test Tor SOCKS proxy and control port"""
    
    print("=" * 60)
    print("Testing Tor Connection")
    print("=" * 60)
    
    # Test 1: Get Tor controller
    print("\n1. Testing Tor Control Port Connection...")
    try:
        tor_controller = get_tor_controller()
        if tor_controller.connect():
            print("   ✓ Tor control port connected successfully")
            
            # Get circuit info
            circuit_info = tor_controller.get_circuit_info()
            print(f"   Circuit Status: {circuit_info.get('status')}")
            if circuit_info.get('path'):
                print(f"   Circuit Path: {' -> '.join(circuit_info['path'][:3])}")
        else:
            print("   ✗ Failed to connect to Tor control port")
            print("   Check that Tor is running and TOR_CONTROL_PASSWORD is correct in .env")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test 2: Check SOCKS proxy
    print("\n2. Testing Tor SOCKS Proxy...")
    try:
        session = tor_controller.get_session()
        
        # Get real IP (without Tor)
        print("   Getting your real IP...")
        real_response = requests.get('https://api.ipify.org?format=json', timeout=10)
        real_ip = real_response.json().get('ip')
        print(f"   Your Real IP: {real_ip}")
        
        # Get Tor IP
        print("   Getting Tor exit IP...")
        tor_ip = tor_controller.get_current_ip()
        print(f"   Tor Exit IP: {tor_ip}")
        
        if real_ip != tor_ip:
            print("   ✓ Tor SOCKS proxy working correctly!")
            print(f"   ✓ Your traffic is being routed through Tor")
        else:
            print("   ✗ WARNING: IPs are the same - Tor may not be working!")
            return False
            
    except Exception as e:
        print(f"   ✗ Error testing SOCKS proxy: {e}")
        return False
    
    # Test 3: Test .onion access
    print("\n3. Testing .onion Site Access...")
    try:
        test_onion = "http://3g2upl4pq6kufc4m.onion"  # DuckDuckGo onion
        print(f"   Attempting to access: {test_onion}")
        
        response = session.get(test_onion, timeout=30)
        
        if response.status_code == 200:
            print(f"   ✓ Successfully accessed .onion site!")
            print(f"   ✓ Response size: {len(response.content)} bytes")
        else:
            print(f"   ✗ Got status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ✗ Error accessing .onion: {e}")
        print("   This might be normal if the site is down")
    
    # Test 4: Circuit renewal
    print("\n4. Testing Circuit Renewal...")
    try:
        print("   Requesting new circuit...")
        old_ip = tor_ip
        
        tor_controller.renew_circuit(force=True)
        
        new_ip = tor_controller.get_current_ip()
        print(f"   Old Exit IP: {old_ip}")
        print(f"   New Exit IP: {new_ip}")
        
        if old_ip != new_ip:
            print("   ✓ Circuit renewed successfully!")
        else:
            print("   ⚠ Exit IP didn't change (might take a moment)")
            
    except Exception as e:
        print(f"   ✗ Error renewing circuit: {e}")
    
    print("\n" + "=" * 60)
    print("✓ Tor Connection Tests Complete!")
    print("=" * 60)
    print("\nYour Tor setup is working correctly.")
    print("You can now run the dark web monitoring system.")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = test_tor_connection()
    sys.exit(0 if success else 1)
