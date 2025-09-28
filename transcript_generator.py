#!/usr/bin/env python3
"""
YouTube Transcript Generator Script
==================================

এই স্ক্রিপ্টটি youtube-transcript-api ব্যবহার করে যেকোনো YouTube ভিডিওর ট্রান্সক্রিপ্ট বের করে।

Features:
- YouTube URL থেকে ভিডিও ID বের করা
- ট্রান্সক্রিপ্ট সংগ্রহ করা
- বিভিন্ন ভাষার সাপোর্ট
- ট্রান্সক্রিপ্ট অনুবাদ
- JSON, SRT, TXT ফরম্যাটে সেভ করা
- Error handling

Usage:
    python transcript_generator.py <youtube_url>
    python transcript_generator.py <youtube_url> --language bn
    python transcript_generator.py <youtube_url> --translate hi
    python transcript_generator.py <youtube_url> --format srt
"""

import re
import json
import argparse
import sys
from typing import List, Dict, Optional
from urllib.parse import urlparse, parse_qs

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api.formatters import JSONFormatter, SRTFormatter, TextFormatter
except ImportError:
    print("Error: youtube-transcript-api not installed!")
    print("Install it using: pip install youtube-transcript-api")
    sys.exit(1)


class YouTubeTranscriptGenerator:
    """YouTube ট্রান্সক্রিপ্ট জেনারেটর ক্লাস"""
    
    def __init__(self):
        self.api = YouTubeTranscriptApi()
        
    def extract_video_id(self, url: str) -> Optional[str]:
        """
        YouTube URL থেকে ভিডিও ID বের করে
        
        Args:
            url: YouTube video URL
            
        Returns:
            Video ID অথবা None যদি invalid URL হয়
        """
        # বিভিন্ন YouTube URL patterns
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        # যদি URL এ শুধু video ID থাকে
        if len(url) == 11 and re.match(r'^[a-zA-Z0-9_-]+$', url):
            return url
            
        return None
    
    def get_available_transcripts(self, video_id: str) -> List[Dict]:
        """
        ভিডিওর জন্য উপলব্ধ ট্রান্সক্রিপ্টের তালিকা

        Args:
            video_id: YouTube video ID

        Returns:
            Available transcripts list
        """
        try:
            transcript_list = YouTubeTranscriptApi().list(video_id)
            transcripts = []

            for transcript in transcript_list:
                transcripts.append({
                    'language': transcript.language,
                    'language_code': transcript.language_code,
                    'is_generated': transcript.is_generated,
                    'is_translatable': transcript.is_translatable
                })

            return transcripts
        except Exception as e:
            print(f"Error getting transcript list: {e}")
            return []
    
    def get_transcript(self, video_id: str, languages: List[str] = None) -> Optional[List[Dict]]:
        """
        ভিডিওর ট্রান্সক্রিপ্ট সংগ্রহ করে

        Args:
            video_id: YouTube video ID
            languages: Preferred languages list (default: ['en'])

        Returns:
            Transcript data অথবা None
        """
        if languages is None:
            languages = ['en']

        try:
            transcript = YouTubeTranscriptApi().fetch(video_id, languages=languages)
            return transcript
        except Exception as e:
            print(f"Error getting transcript: {e}")
            return None
    
    def translate_transcript(self, video_id: str, target_language: str, 
                           source_languages: List[str] = None) -> Optional[List[Dict]]:
        """
        ট্রান্সক্রিপ্ট অনুবাদ করে
        
        Args:
            video_id: YouTube video ID
            target_language: Target language code
            source_languages: Source languages to try
            
        Returns:
            Translated transcript অথবা None
        """
        if source_languages is None:
            source_languages = ['en']
            
        try:
            transcript_list = YouTubeTranscriptApi().list(video_id)

            # Source transcript খুঁজে বের করা
            for lang in source_languages:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    translated = transcript.translate(target_language)
                    return translated.fetch()
                except:
                    continue

            print(f"Could not find transcript in languages: {source_languages}")
            return None

        except Exception as e:
            print(f"Error translating transcript: {e}")
            return None
    
    def format_transcript(self, transcript: List[Dict], format_type: str = 'txt') -> str:
        """
        ট্রান্সক্রিপ্টকে বিভিন্ন ফরম্যাটে রূপান্তর করে
        
        Args:
            transcript: Transcript data
            format_type: Output format ('txt', 'json', 'srt')
            
        Returns:
            Formatted transcript string
        """
        if format_type.lower() == 'json':
            formatter = JSONFormatter()
            return formatter.format_transcript(transcript)
        elif format_type.lower() == 'srt':
            formatter = SRTFormatter()
            return formatter.format_transcript(transcript)
        else:  # txt format
            formatter = TextFormatter()
            return formatter.format_transcript(transcript)
    
    def save_transcript(self, transcript: List[Dict], filename: str, format_type: str = 'txt'):
        """
        ট্রান্সক্রিপ্ট ফাইলে সেভ করে
        
        Args:
            transcript: Transcript data
            filename: Output filename
            format_type: Output format
        """
        formatted_content = self.format_transcript(transcript, format_type)
        
        # File extension যোগ করা
        if not filename.endswith(f'.{format_type}'):
            filename = f"{filename}.{format_type}"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(formatted_content)
            print(f"Transcript saved to: {filename}")
        except Exception as e:
            print(f"Error saving file: {e}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='YouTube Transcript Generator')
    parser.add_argument('url', help='YouTube video URL or video ID')
    parser.add_argument('--language', '-l', nargs='+', default=['en'], 
                       help='Preferred languages (default: en)')
    parser.add_argument('--translate', '-t', help='Translate to language code')
    parser.add_argument('--format', '-f', choices=['txt', 'json', 'srt'], 
                       default='txt', help='Output format (default: txt)')
    parser.add_argument('--output', '-o', help='Output filename')
    parser.add_argument('--list', action='store_true', 
                       help='List available transcripts')
    
    args = parser.parse_args()
    
    # Generator instance তৈরি করা
    generator = YouTubeTranscriptGenerator()
    
    # Video ID বের করা
    video_id = generator.extract_video_id(args.url)
    if not video_id:
        print("Error: Invalid YouTube URL or video ID")
        sys.exit(1)
    
    print(f"Video ID: {video_id}")
    
    # Available transcripts list করা
    if args.list:
        transcripts = generator.get_available_transcripts(video_id)
        if transcripts:
            print("\nAvailable transcripts:")
            for t in transcripts:
                status = "Generated" if t['is_generated'] else "Manual"
                translatable = "Translatable" if t['is_translatable'] else "Not translatable"
                print(f"  {t['language']} ({t['language_code']}) - {status}, {translatable}")
        else:
            print("No transcripts available for this video")
        return
    
    # Transcript সংগ্রহ করা
    if args.translate:
        print(f"Getting transcript and translating to: {args.translate}")
        transcript = generator.translate_transcript(video_id, args.translate, args.language)
    else:
        print(f"Getting transcript in languages: {args.language}")
        transcript = generator.get_transcript(video_id, args.language)
    
    if not transcript:
        print("Could not get transcript for this video")
        sys.exit(1)
    
    print(f"Found transcript with {len(transcript)} segments")
    
    # Output filename তৈরি করা
    if args.output:
        filename = args.output
    else:
        lang_suffix = args.translate if args.translate else args.language[0]
        filename = f"{video_id}_{lang_suffix}_transcript"
    
    # Transcript সেভ করা
    generator.save_transcript(transcript, filename, args.format)
    
    # Preview দেখানো
    print(f"\nPreview (first 3 segments):")
    for i, segment in enumerate(transcript[:3]):
        try:
            if hasattr(segment, 'start'):
                timestamp = f"[{segment.start:.1f}s]"
            elif hasattr(segment, '__dict__') and 'start' in segment.__dict__:
                timestamp = f"[{segment.__dict__['start']:.1f}s]"
            else:
                timestamp = f"[{i+1}]"

            if hasattr(segment, 'text'):
                text = segment.text
            elif hasattr(segment, '__dict__') and 'text' in segment.__dict__:
                text = segment.__dict__['text']
            else:
                text = str(segment)

            print(f"{timestamp} {text}")
        except Exception as e:
            print(f"[{i+1}] {str(segment)}")

    if len(transcript) > 3:
        print(f"... and {len(transcript) - 3} more segments")


if __name__ == "__main__":
    main()
