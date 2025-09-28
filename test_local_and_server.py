#!/usr/bin/env python3
"""
Comprehensive Test for Local and Server Deployment
Tests both local development and production server
"""

import requests
import json
from bs4 import BeautifulSoup
import time
import sys

def test_endpoint(url, name):
    """Test a specific endpoint"""
    print(f"\n🧪 Testing {name}: {url}")
    print("-" * 60)
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    try:
        # 1. GET request
        print("1️⃣ Testing GET request...")
        start_time = time.time()
        response = session.get(url, timeout=30)
        get_time = time.time() - start_time
        
        print(f"   Status: {response.status_code}")
        print(f"   Time: {get_time:.2f}s")
        print(f"   Size: {len(response.content)} bytes")
        
        if response.status_code != 200:
            print(f"   ❌ GET failed: {response.text[:200]}")
            return False
        
        # 2. Extract CSRF token
        soup = BeautifulSoup(response.content, 'html.parser')
        csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        
        if not csrf_token:
            print("   ❌ CSRF token not found")
            return False
        
        csrf_value = csrf_token.get('value')
        print(f"   ✅ CSRF token: {csrf_value[:15]}...")
        
        # 3. Check required elements
        required_elements = [
            ('transcript-form', 'form'),
            ('transcript-container', 'div'),
            ('summary-container', 'div'),
            ('video-container', 'div')
        ]
        
        for element_id, tag in required_elements:
            element = soup.find(tag, {'id': element_id})
            if element:
                print(f"   ✅ {element_id} found")
            else:
                print(f"   ❌ {element_id} missing")
        
        # 4. Test AJAX POST
        print("\n2️⃣ Testing AJAX POST...")
        
        form_data = {
            'csrfmiddlewaretoken': csrf_value,
            'youtube_url': 'https://www.youtube.com/watch?v=ddq8JIMhz7c',
            'language': 'en',
            'generate_summary': 'on'
        }
        
        headers = {
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': url,
            'Accept': 'application/json, text/html, */*',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        print(f"   📤 Sending AJAX POST...")
        start_time = time.time()
        response = session.post(url, data=form_data, headers=headers, timeout=120)
        post_time = time.time() - start_time
        
        print(f"   Status: {response.status_code}")
        print(f"   Time: {post_time:.2f}s")
        print(f"   Size: {len(response.content)} bytes")
        print(f"   Content-Type: {response.headers.get('content-type', 'unknown')}")
        
        # 5. Analyze response
        content_type = response.headers.get('content-type', '')
        
        if 'application/json' in content_type:
            print("   ✅ JSON response detected")
            try:
                data = response.json()
                print(f"   📊 JSON keys: {list(data.keys())}")
                
                if data.get('success'):
                    print(f"   ✅ Success: True")
                    print(f"   📝 Segments: {data.get('total_segments', 0)}")
                    print(f"   🧠 Summary: {len(data.get('summary', ''))} chars")
                    print(f"   🎬 Video ID: {data.get('video_id', 'N/A')}")
                    
                    if data.get('transcript') and len(data['transcript']) > 0:
                        sample = data['transcript'][0]
                        print(f"   📄 Sample: {sample.get('timestamp', '00:00')} {sample.get('text', '')[:30]}...")
                        return True
                    else:
                        print(f"   ❌ No transcript data in response")
                        return False
                else:
                    print(f"   ❌ Success: False")
                    print(f"   ❌ Error: {data.get('error', 'Unknown')}")
                    return False
                    
            except json.JSONDecodeError as e:
                print(f"   ❌ JSON decode error: {e}")
                print(f"   📄 Response preview: {response.text[:200]}...")
                return False
                
        else:
            print("   📄 HTML response detected")
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Check for errors
            errors = soup.find_all(['div'], class_=['alert-danger', 'error', 'alert-error'])
            if errors:
                print("   ❌ Errors found:")
                for error in errors:
                    print(f"      {error.get_text(strip=True)}")
                return False
            
            # Check for transcript
            transcript_container = soup.find('div', {'id': 'transcript-container'})
            if transcript_container:
                segments = transcript_container.find_all('div', class_='transcript-segment')
                print(f"   📝 HTML segments: {len(segments)}")
                
                if len(segments) > 0:
                    return True
                else:
                    print("   ❌ No transcript segments in HTML")
                    return False
            else:
                print("   ❌ No transcript container in HTML")
                return False
        
    except requests.exceptions.Timeout:
        print("   ❌ Request timeout")
        return False
    except requests.exceptions.ConnectionError:
        print("   ❌ Connection error")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    print("🚀 TubeScript AI - Comprehensive Test")
    print("=" * 80)
    
    # Test endpoints
    endpoints = [
        ("http://127.0.0.1:8000", "Local Development"),
        ("https://youtubesummarypro.com", "Production Server")
    ]
    
    results = {}
    
    for url, name in endpoints:
        try:
            result = test_endpoint(url, name)
            results[name] = result
        except KeyboardInterrupt:
            print("\n⏹️ Test interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Test failed for {name}: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 TEST SUMMARY")
    print("=" * 80)
    
    for name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{name:20} : {status}")
    
    # Overall result
    all_passed = all(results.values())
    if all_passed:
        print("\n🎉 All tests PASSED! Your application is working correctly!")
    else:
        print("\n❌ Some tests FAILED! Please check the issues above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
