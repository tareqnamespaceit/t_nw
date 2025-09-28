#!/usr/bin/env python3
"""
Test Production Server Only
"""

import requests
import json
from bs4 import BeautifulSoup
import time

def test_production():
    """Test production server"""
    
    url = "https://youtubesummarypro.com"
    print(f"🧪 Testing Production: {url}")
    print("=" * 50)
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    try:
        # 1. GET request
        print("1️⃣ GET request...")
        response = session.get(url, timeout=30)
        print(f"   Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ Failed: {response.text[:200]}")
            return False
        
        # 2. Extract CSRF
        soup = BeautifulSoup(response.content, 'html.parser')
        csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        
        if not csrf_token:
            print("   ❌ No CSRF token")
            return False
        
        csrf_value = csrf_token.get('value')
        print(f"   ✅ CSRF: {csrf_value[:10]}...")
        
        # 3. AJAX POST
        print("\n2️⃣ AJAX POST...")
        
        form_data = {
            'csrfmiddlewaretoken': csrf_value,
            'youtube_url': 'https://www.youtube.com/watch?v=ddq8JIMhz7c',
            'language': 'en',
            'generate_summary': 'on'
        }
        
        headers = {
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': url,
            'Accept': 'application/json, text/html, */*'
        }
        
        start_time = time.time()
        response = session.post(url, data=form_data, headers=headers, timeout=120)
        elapsed = time.time() - start_time
        
        print(f"   Status: {response.status_code}")
        print(f"   Time: {elapsed:.2f}s")
        print(f"   Size: {len(response.content)} bytes")
        print(f"   Type: {response.headers.get('content-type', 'unknown')}")
        
        # 4. Check response
        if 'application/json' in response.headers.get('content-type', ''):
            try:
                data = response.json()
                print(f"   📊 Keys: {list(data.keys())}")
                
                if data.get('success'):
                    segments = data.get('total_segments', 0)
                    summary_len = len(data.get('summary', ''))
                    
                    print(f"   ✅ Success: True")
                    print(f"   📝 Segments: {segments}")
                    print(f"   🧠 Summary: {summary_len} chars")
                    
                    if segments > 0:
                        print(f"   🎉 Production test PASSED!")
                        return True
                    else:
                        print(f"   ❌ No transcript segments")
                        return False
                else:
                    print(f"   ❌ Success: False")
                    print(f"   ❌ Error: {data.get('error', 'Unknown')}")
                    return False
                    
            except json.JSONDecodeError:
                print(f"   ❌ Invalid JSON")
                print(f"   📄 Response: {response.text[:200]}...")
                return False
        else:
            print(f"   📄 HTML response")
            return False
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_production()
    if success:
        print("\n🎉 Production server is working!")
    else:
        print("\n❌ Production server has issues!")
    
    exit(0 if success else 1)
