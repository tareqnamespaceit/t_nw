"""
YouTube Transcript Generator for Django
Handles transcript extraction from YouTube videos
"""

import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable


class YouTubeTranscriptGenerator:
    """YouTube Transcript Generator with proxy support"""
    
    def __init__(self, proxy_config=None):
        """Initialize with optional proxy configuration"""
        self.proxy_config = proxy_config
        self.api = YouTubeTranscriptApi()
    
    def extract_video_id(self, url):
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
            r'^([a-zA-Z0-9_-]{11})$'  # Direct video ID
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError(f"Invalid YouTube URL: {url}")
    
    def get_transcript(self, video_id, languages=['en']):
        """Get transcript for a video"""
        try:
            # Fetch transcript
            transcript_data = self.api.fetch(video_id, languages=languages)
            
            # Convert to list of dictionaries
            transcript_list = []
            for entry in transcript_data:
                if hasattr(entry, 'text') and hasattr(entry, 'start'):
                    # Handle FetchedTranscript objects
                    transcript_list.append({
                        'text': entry.text,
                        'start': entry.start,
                        'duration': getattr(entry, 'duration', 0)
                    })
                elif isinstance(entry, dict):
                    # Handle dictionary entries
                    transcript_list.append({
                        'text': entry.get('text', ''),
                        'start': entry.get('start', 0),
                        'duration': entry.get('duration', 0)
                    })
                else:
                    # Handle other formats
                    transcript_list.append({
                        'text': str(entry),
                        'start': 0,
                        'duration': 0
                    })
            
            return transcript_list
            
        except TranscriptsDisabled:
            raise Exception("Transcripts are disabled for this video")
        except NoTranscriptFound:
            raise Exception("No transcript found for this video")
        except VideoUnavailable:
            raise Exception("Video is unavailable")
        except Exception as e:
            raise Exception(f"Failed to fetch transcript: {str(e)}")
    
    def format_timestamp(self, seconds):
        """Format seconds to MM:SS format"""
        try:
            seconds = float(seconds)
            minutes = int(seconds // 60)
            seconds = int(seconds % 60)
            return f"{minutes:02d}:{seconds:02d}"
        except (ValueError, TypeError):
            return "00:00"
    
    def process_transcript(self, video_url, language='en'):
        """Process a YouTube video and return formatted transcript"""
        try:
            # Extract video ID
            video_id = self.extract_video_id(video_url)
            
            # Get transcript
            transcript_data = self.get_transcript(video_id, [language, 'en'])
            
            # Format transcript
            formatted_transcript = []
            for entry in transcript_data:
                formatted_entry = {
                    'timestamp': self.format_timestamp(entry.get('start', 0)),
                    'text': entry.get('text', '').strip(),
                    'start_time': entry.get('start', 0),
                    'duration': entry.get('duration', 0)
                }
                formatted_transcript.append(formatted_entry)
            
            return {
                'success': True,
                'video_id': video_id,
                'transcript': formatted_transcript,
                'total_segments': len(formatted_transcript)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'video_id': None,
                'transcript': [],
                'total_segments': 0
            }
    
    def get_transcript_text(self, video_url, language='en'):
        """Get plain text transcript"""
        result = self.process_transcript(video_url, language)
        
        if result['success']:
            text_parts = [entry['text'] for entry in result['transcript']]
            return ' '.join(text_parts)
        else:
            raise Exception(result['error'])
    
    def generate_summary_points(self, transcript_text, max_points=5):
        """Generate summary points from transcript text"""
        if not transcript_text:
            return []
        
        # Simple summary generation (can be enhanced with AI)
        sentences = transcript_text.split('. ')
        
        # Filter out very short sentences
        meaningful_sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Take evenly distributed sentences
        if len(meaningful_sentences) <= max_points:
            return meaningful_sentences
        
        step = len(meaningful_sentences) // max_points
        summary_points = []
        
        for i in range(0, len(meaningful_sentences), step):
            if len(summary_points) < max_points:
                sentence = meaningful_sentences[i].strip()
                if sentence and not sentence.endswith('.'):
                    sentence += '.'
                summary_points.append(sentence)
        
        return summary_points[:max_points]
