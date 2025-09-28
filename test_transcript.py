#!/usr/bin/env python
"""
Test script to verify transcript generation functionality
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tubescript_ai.settings')
django.setup()

from transcript.views import TranscriptGeneratorView
from transcript.forms import YouTubeTranscriptForm
from django.test import RequestFactory
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.backends.db import SessionStore

def test_transcript_generation():
    """Test transcript generation with a sample YouTube URL"""
    
    # Test URL - Huberman Lab podcast (known to have transcripts)
    test_url = "https://www.youtube.com/watch?v=ddq8JIMhz7c"
    
    print("🧪 Testing YouTube Transcript Generation")
    print(f"📺 Test URL: {test_url}")
    print("-" * 50)
    
    # Create a mock request
    factory = RequestFactory()
    request = factory.post('/', {
        'youtube_url': test_url,
        'language': 'en'
    })
    
    # Add session and messages
    request.session = SessionStore()
    request._messages = FallbackStorage(request)
    request.user = None  # Anonymous user
    
    # Test form validation
    form = YouTubeTranscriptForm({
        'youtube_url': test_url,
        'language': 'en'
    })
    
    print("✅ Form Validation:")
    if form.is_valid():
        print("   ✓ Form is valid")
        print(f"   ✓ Cleaned URL: {form.cleaned_data['youtube_url']}")
        print(f"   ✓ Language: {form.cleaned_data['language']}")
    else:
        print("   ❌ Form validation failed:")
        for field, errors in form.errors.items():
            print(f"      {field}: {errors}")
        return False
    
    # Test video ID extraction
    from transcript.views import extract_video_id
    video_id = extract_video_id(test_url)
    print(f"   ✓ Video ID extracted: {video_id}")
    
    # Test transcript API
    print("\n🔄 Testing Transcript API:")
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        
        # Test list transcripts
        transcript_list = YouTubeTranscriptApi().list(video_id)
        print(f"   ✓ Available transcripts found: {len(list(transcript_list))}")
        
        # Test fetch transcript
        transcript_data = YouTubeTranscriptApi().fetch(video_id, languages=['en'])
        print(f"   ✓ Transcript fetched: {len(transcript_data)} segments")
        
        # Show sample segments
        print("\n📝 Sample Transcript Segments:")
        for i, segment in enumerate(transcript_data[:3]):
            if hasattr(segment, 'start') and hasattr(segment, 'text'):
                print(f"   [{segment.start:.1f}s] {segment.text}")
            else:
                print(f"   [Segment {i+1}] {str(segment)}")
        
        if len(transcript_data) > 3:
            print(f"   ... and {len(transcript_data) - 3} more segments")
            
        return True
        
    except Exception as e:
        print(f"   ❌ Transcript API error: {e}")
        return False

def test_database_operations():
    """Test database model operations"""
    print("\n💾 Testing Database Operations:")
    
    try:
        from transcript.models import VideoTranscript, UserUsage
        
        # Test VideoTranscript model
        video_transcript = VideoTranscript.objects.create(
            video_id='test123',
            video_url='https://www.youtube.com/watch?v=test123',
            language='en',
            status='completed',
            transcript_data=[{'start': 0, 'text': 'Test transcript'}],
            summary='Test summary'
        )
        print("   ✓ VideoTranscript created successfully")
        
        # Test UserUsage model
        user_usage = UserUsage.objects.create(
            ip_address='127.0.0.1'
        )
        print("   ✓ UserUsage created successfully")
        
        # Clean up test data
        video_transcript.delete()
        user_usage.delete()
        print("   ✓ Test data cleaned up")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Database error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 TubeScript AI - Test Suite")
    print("=" * 50)
    
    # Test 1: Transcript Generation
    test1_result = test_transcript_generation()
    
    # Test 2: Database Operations
    test2_result = test_database_operations()
    
    # Summary
    print("\n📊 Test Results Summary:")
    print("-" * 30)
    print(f"Transcript Generation: {'✅ PASS' if test1_result else '❌ FAIL'}")
    print(f"Database Operations:   {'✅ PASS' if test2_result else '❌ FAIL'}")
    
    if test1_result and test2_result:
        print("\n🎉 All tests passed! Your application is ready to use.")
        print("\n🌐 Start the server with: python manage.py runserver")
        print("📱 Open browser at: http://127.0.0.1:8000/")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
    
    return test1_result and test2_result

if __name__ == '__main__':
    main()
