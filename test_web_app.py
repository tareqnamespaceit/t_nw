#!/usr/bin/env python
"""
Test script to verify web application transcript generation
"""

import requests
from bs4 import BeautifulSoup
import re

def test_web_transcript_generation():
    """Test transcript generation through web interface"""
    
    base_url = "http://127.0.0.1:8000/"
    test_url = "https://www.youtube.com/watch?v=ddq8JIMhz7c"
    
    print("🌐 Testing Web Application Transcript Generation")
    print(f"📺 Test URL: {test_url}")
    print("-" * 60)
    
    # Create a session to maintain cookies
    session = requests.Session()
    
    try:
        # Step 1: Get the form page and CSRF token
        print("1️⃣ Getting form page...")
        response = session.get(base_url)
        
        if response.status_code != 200:
            print(f"❌ Failed to load page. Status: {response.status_code}")
            return False
        
        print(f"✅ Page loaded successfully (Status: {response.status_code})")
        
        # Extract CSRF token
        soup = BeautifulSoup(response.content, 'html.parser')
        csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        
        if not csrf_token:
            print("❌ CSRF token not found")
            return False
        
        csrf_value = csrf_token.get('value')
        print(f"✅ CSRF token extracted: {csrf_value[:20]}...")
        
        # Step 2: Submit the form
        print("\n2️⃣ Submitting transcript generation form...")
        
        form_data = {
            'csrfmiddlewaretoken': csrf_value,
            'youtube_url': test_url,
            'language': 'en',
            'generate_summary': 'on'
        }
        
        response = session.post(base_url, data=form_data)
        
        if response.status_code != 200:
            print(f"❌ Form submission failed. Status: {response.status_code}")
            return False
        
        print(f"✅ Form submitted successfully (Status: {response.status_code})")
        
        # Step 3: Check if transcript was generated
        print("\n3️⃣ Checking transcript generation...")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Check for success message
        success_messages = soup.find_all('div', class_=re.compile(r'.*alert.*success.*'))
        if success_messages:
            print("✅ Success message found")
            for msg in success_messages:
                print(f"   📝 {msg.get_text().strip()}")
        
        # Check for transcript segments
        transcript_segments = soup.find_all('div', class_='transcript-segment')
        
        if transcript_segments:
            print(f"✅ Transcript generated with {len(transcript_segments)} segments")
            
            # Show first few segments
            print("\n📝 Sample transcript segments:")
            for i, segment in enumerate(transcript_segments[:3]):
                timestamp = segment.find('span', class_=re.compile(r'.*text-blue.*'))
                text = segment.find('p', class_='segment-text')
                
                if timestamp and text:
                    print(f"   {timestamp.get_text().strip()} {text.get_text().strip()}")
                else:
                    print(f"   Segment {i+1}: {segment.get_text().strip()[:100]}...")
            
            if len(transcript_segments) > 3:
                print(f"   ... and {len(transcript_segments) - 3} more segments")
        else:
            print("❌ No transcript segments found")
            return False
        
        # Check for summary
        summary_content = soup.find('div', id='summary-content')
        if summary_content and summary_content.get_text().strip():
            summary_text = summary_content.get_text().strip()
            print(f"\n✅ Summary generated ({len(summary_text)} characters)")
            print(f"📄 Summary preview: {summary_text[:200]}...")
        else:
            print("\n⚠️  No summary found (this might be expected)")
        
        # Check for video embed
        video_iframe = soup.find('iframe', src=re.compile(r'youtube\.com/embed'))
        if video_iframe:
            print("✅ Video embed found")
        else:
            print("⚠️  Video embed not found")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Make sure Django server is running at http://127.0.0.1:8000/")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    """Run web application test"""
    print("🚀 TubeScript AI - Web Application Test")
    print("=" * 60)
    
    result = test_web_transcript_generation()
    
    print("\n📊 Test Results:")
    print("-" * 30)
    if result:
        print("🎉 Web application test PASSED!")
        print("\n✨ Your Django application is working correctly!")
        print("🌐 You can now use the web interface to generate transcripts")
        print("📱 Open http://127.0.0.1:8000/ in your browser")
    else:
        print("❌ Web application test FAILED!")
        print("\n🔧 Please check:")
        print("   - Django server is running")
        print("   - No errors in server logs")
        print("   - Database is properly configured")
    
    return result

if __name__ == '__main__':
    main()
