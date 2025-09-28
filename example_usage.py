#!/usr/bin/env python3
"""
YouTube Transcript Generator - Example Usage
==========================================

এই ফাইলটি দেখায় কিভাবে transcript_generator.py script ব্যবহার করতে হয়।
"""

from transcript_generator import YouTubeTranscriptGenerator

def example_basic_usage():
    """Basic usage example"""
    print("=== Basic Usage Example ===")
    
    # Generator instance তৈরি করা
    generator = YouTubeTranscriptGenerator()
    
    # YouTube URL
    url = "https://www.youtube.com/watch?v=ddq8JIMhz7c"
    
    # Video ID বের করা
    video_id = generator.extract_video_id(url)
    print(f"Video ID: {video_id}")
    
    # Transcript সংগ্রহ করা
    transcript = generator.get_transcript(video_id)
    
    if transcript:
        print(f"Found {len(transcript)} segments")
        
        # প্রথম 3টি segment দেখানো
        for i, segment in enumerate(transcript[:3]):
            print(f"[{segment['start']:.1f}s] {segment['text']}")
        
        # Text format এ সেভ করা
        generator.save_transcript(transcript, f"{video_id}_transcript", 'txt')
        print("Transcript saved as text file")
    else:
        print("Could not get transcript")

def example_language_support():
    """Language support example"""
    print("\n=== Language Support Example ===")
    
    generator = YouTubeTranscriptGenerator()
    url = "https://www.youtube.com/watch?v=ddq8JIMhz7c"
    video_id = generator.extract_video_id(url)
    
    # Available transcripts দেখা
    available = generator.get_available_transcripts(video_id)
    print("Available transcripts:")
    for t in available:
        print(f"  {t['language']} ({t['language_code']})")
    
    # বিভিন্ন ভাষায় transcript চেষ্টা করা
    languages_to_try = ['bn', 'hi', 'en']
    transcript = generator.get_transcript(video_id, languages_to_try)
    
    if transcript:
        print(f"Got transcript in one of: {languages_to_try}")

def example_translation():
    """Translation example"""
    print("\n=== Translation Example ===")
    
    generator = YouTubeTranscriptGenerator()
    url = "https://www.youtube.com/watch?v=ddq8JIMhz7c"
    video_id = generator.extract_video_id(url)
    
    # ইংরেজি transcript কে বাংলায় অনুবাদ করা
    translated = generator.translate_transcript(video_id, 'bn', ['en'])
    
    if translated:
        print("Translated to Bengali:")
        for segment in translated[:2]:
            print(f"[{segment['start']:.1f}s] {segment['text']}")
        
        # অনুবাদিত transcript সেভ করা
        generator.save_transcript(translated, f"{video_id}_bengali", 'txt')

def example_different_formats():
    """Different format example"""
    print("\n=== Different Formats Example ===")
    
    generator = YouTubeTranscriptGenerator()
    url = "https://www.youtube.com/watch?v=ddq8JIMhz7c"
    video_id = generator.extract_video_id(url)
    
    transcript = generator.get_transcript(video_id)
    
    if transcript:
        # বিভিন্ন ফরম্যাটে সেভ করা
        formats = ['txt', 'json', 'srt']
        
        for fmt in formats:
            filename = f"{video_id}_transcript"
            generator.save_transcript(transcript, filename, fmt)
            print(f"Saved as {fmt.upper()} format")

def example_error_handling():
    """Error handling example"""
    print("\n=== Error Handling Example ===")
    
    generator = YouTubeTranscriptGenerator()
    
    # Invalid URL test
    invalid_url = "https://invalid-url.com"
    video_id = generator.extract_video_id(invalid_url)
    print(f"Invalid URL result: {video_id}")
    
    # Non-existent video test
    fake_id = "invalid_video_id"
    transcript = generator.get_transcript(fake_id)
    print(f"Non-existent video result: {transcript}")

if __name__ == "__main__":
    print("YouTube Transcript Generator - Examples")
    print("=" * 50)
    
    try:
        example_basic_usage()
        example_language_support()
        example_translation()
        example_different_formats()
        example_error_handling()
        
        print("\n" + "=" * 50)
        print("All examples completed!")
        
    except Exception as e:
        print(f"Error running examples: {e}")
        print("Make sure you have installed: pip install youtube-transcript-api")
