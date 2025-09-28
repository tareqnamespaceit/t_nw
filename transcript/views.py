from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
import json
import re
import os
from datetime import datetime

from .models import VideoTranscript, TranscriptRequest, UserUsage
from .forms import YouTubeTranscriptForm, TranslationForm
from django.conf import settings

# Import transcript generator from local module
try:
    from .transcript_generator import YouTubeTranscriptGenerator
except ImportError:
    # Fallback if module not found
    YouTubeTranscriptGenerator = None


def get_client_ip(request):
    """Client IP address বের করে"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_youtube_api_instance(request=None):
    """YouTube Transcript API instance with proxy configuration"""
    from youtube_transcript_api import YouTubeTranscriptApi

    proxy_config = getattr(settings, 'YOUTUBE_PROXY_CONFIG', {})

    # Check if we're in production (multiple detection methods)
    is_production = (
        os.environ.get('DJANGO_ENV') == 'production' or
        proxy_config.get('enabled', False) or
        getattr(settings, 'IS_PRODUCTION', False) or
        'youtubesummarypro.com' in str(getattr(settings, 'ALLOWED_HOSTS', [])) or
        not settings.DEBUG
    )

    # Runtime domain detection
    if request and hasattr(request, 'get_host'):
        host = request.get_host()
        if 'youtubesummarypro.com' in host:
            is_production = True
            print(f"🌐 Production domain detected: {host}")

    # Force production for specific domain
    if 'youtubesummarypro.com' in str(getattr(settings, 'ALLOWED_HOSTS', [])):
        is_production = True

    if is_production and proxy_config:
        try:
            print(f"🌐 Using proxy configuration for production...")

            # Test proxy connection first
            import requests
            proxy_url = f"http://{proxy_config['proxy_username']}:{proxy_config['proxy_password']}@{proxy_config['proxy_host']}:{proxy_config['proxy_port']}/"

            try:
                test_response = requests.get(
                    "https://httpbin.org/ip",
                    proxies={
                        "http": proxy_url,
                        "https": proxy_url
                    },
                    timeout=10
                )
                print(f"✅ Proxy connection successful")

                # Return standard API instance (proxy will be handled at network level)
                return YouTubeTranscriptApi()

            except Exception as proxy_error:
                print(f"⚠️ Proxy test failed: {proxy_error}")
                print(f"🔄 Falling back to direct connection...")
                return YouTubeTranscriptApi()

        except Exception as e:
            print(f"❌ Proxy setup failed: {e}")
            print(f"🔄 Falling back to direct connection...")
            return YouTubeTranscriptApi()
    else:
        print(f"🏠 Using direct connection for development...")
        return YouTubeTranscriptApi()


def generate_gemini_summary(transcript_text):
    """Generate AI summary using Gemini API"""
    try:
        # Check if Gemini API key is available
        api_key = getattr(settings, 'GEMINI_API_KEY', None)
        if not api_key:
            return generate_fallback_summary(transcript_text)

        # TODO: Implement Gemini API integration
        # For now, use fallback summary
        return generate_fallback_summary(transcript_text)

    except Exception as e:
        print(f"Gemini API error: {e}")
        return generate_fallback_summary(transcript_text)


def generate_fallback_summary(transcript_text):
    """Generate summary without AI API (fallback method)"""
    if not transcript_text or len(transcript_text.strip()) < 100:
        return "Summary not available for short transcripts."

    # Clean transcript text
    clean_text = transcript_text.replace('\n', ' ').strip()
    sentences = [s.strip() for s in clean_text.split('. ') if s.strip()]

    # Filter out timestamp patterns and very short sentences
    meaningful_sentences = []
    for sentence in sentences:
        if (len(sentence) > 30 and
            not sentence.startswith('[') and
            not sentence.endswith(']') and
            ':' not in sentence[:10]):  # Remove timestamp patterns
            meaningful_sentences.append(sentence)

    if len(meaningful_sentences) > 8:
        # Create structured summary with key points
        summary_parts = []

        # Introduction (first 2 sentences)
        summary_parts.append("📋 **Key Topics Covered:**")
        summary_parts.extend([f"• {s}." for s in meaningful_sentences[:2]])

        # Main points (middle sentences)
        if len(meaningful_sentences) > 5:
            summary_parts.append("\n🎯 **Main Discussion Points:**")
            middle_start = len(meaningful_sentences) // 3
            middle_end = middle_start + 3
            summary_parts.extend([f"• {s}." for s in meaningful_sentences[middle_start:middle_end]])

        # Conclusion (last 2 sentences)
        if len(meaningful_sentences) > 7:
            summary_parts.append("\n💡 **Key Takeaways:**")
            summary_parts.extend([f"• {s}." for s in meaningful_sentences[-2:]])

        return '\n'.join(summary_parts)

    elif meaningful_sentences:
        summary = "📝 **Summary:** " + '. '.join(meaningful_sentences[:3])
        if not summary.endswith('.'):
            summary += '.'
        return summary
    else:
        return "Unable to generate meaningful summary from this transcript."


def extract_video_id(url):
    """YouTube URL থেকে video ID বের করে"""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


class TranscriptGeneratorView(View):
    """Main transcript generator view"""

    def get(self, request):
        """GET request handler"""
        form = YouTubeTranscriptForm()
        context = {
            'form': form,
            'transcript': None,
            'video_id': None,
            'summary': None,
        }
        return render(request, 'transcript/transcript_generator.html', context)

    def post(self, request):
        """POST request handler"""
        # Enable debug logging for development
        DEBUG_MODE = True  # Set to False for production

        if DEBUG_MODE:
            print(f"🚀 POST request received")

        form = YouTubeTranscriptForm(request.POST)

        if form.is_valid():
            youtube_url = form.cleaned_data['youtube_url']
            language = form.cleaned_data.get('language', 'en')
            generate_summary = form.cleaned_data.get('generate_summary', True)

            if DEBUG_MODE:
                print(f"📝 Form data: URL={youtube_url}, Language={language}, Summary={generate_summary}")

            # Video ID বের করা
            video_id = extract_video_id(youtube_url)

            if DEBUG_MODE:
                print(f"🎬 Video ID extracted: {video_id}")

            if not video_id:
                messages.error(request, 'Invalid YouTube URL')
                return render(request, 'transcript/transcript_generator.html', {'form': form})

            # Usage check
            ip_address = get_client_ip(request)
            user_usage, created = UserUsage.objects.get_or_create(
                user=request.user if request.user.is_authenticated else None,
                ip_address=ip_address
            )

            # Disable usage limit for development
            # if not user_usage.can_make_request():
            #     messages.error(request, 'Daily limit exceeded. Please register for more requests.')
            #     return render(request, 'transcript/transcript_generator.html', {'form': form})

            try:
                if DEBUG_MODE:
                    print(f"🔍 Checking for existing transcript...")

                # Check if transcript already exists
                video_transcript, created = VideoTranscript.objects.get_or_create(
                    video_id=video_id,
                    defaults={
                        'video_url': youtube_url,
                        'language': language,
                        'status': 'processing'
                    }
                )

                if DEBUG_MODE:
                    print(f"📊 VideoTranscript: created={created}, status={video_transcript.status}")
                if created or video_transcript.status == 'failed':
                    if DEBUG_MODE:
                        print(f"🔄 Generating new transcript...")

                    # Generate new transcript
                    generator = YouTubeTranscriptGenerator()

                    # Get transcript using proxy configuration
                    if DEBUG_MODE:
                        print(f"🌐 Using proxy configuration...")

                    # Try with proxy first, then fallback to direct
                    transcript_data = None
                    proxy_config = getattr(settings, 'YOUTUBE_PROXY_CONFIG', {})

                    # Check production status with request context
                    host = request.get_host() if hasattr(request, 'get_host') else 'localhost'
                    is_production_domain = 'youtubesummarypro.com' in host

                    if DEBUG_MODE:
                        print(f"🌐 Host: {host}")
                        print(f"🌐 Is production domain: {is_production_domain}")
                        print(f"🌐 Proxy enabled: {proxy_config.get('enabled', False)}")

                    # Use proxy if enabled OR if production domain detected
                    use_proxy = (
                        proxy_config.get('enabled', False) or
                        is_production_domain
                    )

                    if use_proxy:
                        try:
                            if DEBUG_MODE:
                                print(f"🔄 Attempting with proxy (domain-based: {is_production_domain})...")

                            # Use requests with proxy to fetch transcript
                            import requests
                            from youtube_transcript_api import YouTubeTranscriptApi

                            # Set up proxy for requests
                            proxy_url = f"http://{proxy_config['proxy_username']}:{proxy_config['proxy_password']}@{proxy_config['proxy_host']}:{proxy_config['proxy_port']}/"

                            # Monkey patch requests to use proxy
                            original_get = requests.get
                            original_post = requests.post

                            def proxied_get(*args, **kwargs):
                                kwargs['proxies'] = {'http': proxy_url, 'https': proxy_url}
                                kwargs['timeout'] = kwargs.get('timeout', 30)
                                return original_get(*args, **kwargs)

                            def proxied_post(*args, **kwargs):
                                kwargs['proxies'] = {'http': proxy_url, 'https': proxy_url}
                                kwargs['timeout'] = kwargs.get('timeout', 30)
                                return original_post(*args, **kwargs)

                            # Apply monkey patch
                            requests.get = proxied_get
                            requests.post = proxied_post

                            try:
                                api_instance = YouTubeTranscriptApi()
                                transcript_data = api_instance.fetch(video_id, languages=[language, 'en'])

                                if DEBUG_MODE:
                                    print(f"✅ Proxy transcript fetch successful: {len(transcript_data) if transcript_data else 0} segments")

                            finally:
                                # Restore original methods
                                requests.get = original_get
                                requests.post = original_post

                        except Exception as proxy_error:
                            if DEBUG_MODE:
                                print(f"⚠️ Proxy fetch failed: {proxy_error}")
                                print(f"🔄 Falling back to direct connection...")

                            # Fallback to direct connection
                            try:
                                from youtube_transcript_api import YouTubeTranscriptApi
                                api_instance = YouTubeTranscriptApi()
                                transcript_data = api_instance.fetch(video_id, languages=[language, 'en'])

                                if DEBUG_MODE:
                                    print(f"✅ Direct transcript fetch successful: {len(transcript_data) if transcript_data else 0} segments")

                            except Exception as direct_error:
                                if DEBUG_MODE:
                                    print(f"❌ Direct fetch also failed: {direct_error}")
                                transcript_data = None
                    else:
                        # Direct connection
                        if DEBUG_MODE:
                            print(f"📡 Fetching transcript directly...")

                        try:
                            from youtube_transcript_api import YouTubeTranscriptApi
                            api_instance = YouTubeTranscriptApi()
                            transcript_data = api_instance.fetch(video_id, languages=[language, 'en'])

                            if DEBUG_MODE:
                                print(f"✅ Direct transcript fetched: {len(transcript_data) if transcript_data else 0} segments")

                        except Exception as e:
                            if DEBUG_MODE:
                                print(f"❌ Direct fetch failed: {e}")
                            transcript_data = None

                    if transcript_data:
                        # Format transcript for display
                        formatted_transcript = []
                        transcript_text = ""

                        for segment in transcript_data:
                            # Handle different segment formats from API
                            if hasattr(segment, 'start') and hasattr(segment, 'text'):
                                start_time = segment.start
                                text = segment.text
                                duration = getattr(segment, 'duration', 0)
                            elif isinstance(segment, dict):
                                start_time = segment.get('start', 0)
                                text = segment.get('text', '')
                                duration = segment.get('duration', 0)
                            else:
                                # Fallback for unknown format
                                start_time = 0
                                text = str(segment)
                                duration = 0

                            # Format timestamp
                            minutes = int(start_time // 60)
                            seconds = int(start_time % 60)
                            timestamp = f"{minutes:02d}:{seconds:02d}"

                            formatted_transcript.append({
                                'timestamp': timestamp,
                                'text': text.strip(),
                                'start': start_time,
                                'duration': duration
                            })

                            transcript_text += f"[{timestamp}] {text.strip()}\n"

                        # Update video transcript - save formatted data instead of raw API response
                        video_transcript.transcript_data = formatted_transcript
                        video_transcript.transcript_text = transcript_text
                        video_transcript.status = 'completed'
                        video_transcript.save()

                        # Generate AI summary if requested
                        if generate_summary:
                            summary = generate_gemini_summary(transcript_text)
                            video_transcript.summary = summary
                            video_transcript.save()

                        # Record usage
                        user_usage.increment_usage()

                        # Record request
                        TranscriptRequest.objects.create(
                            user=request.user if request.user.is_authenticated else None,
                            video_transcript=video_transcript,
                            ip_address=ip_address,
                            user_agent=request.META.get('HTTP_USER_AGENT', ''),
                            requested_language=language,
                            translation_requested=False
                        )

                        messages.success(request, 'Transcript generated successfully!')

                        print(f"✅ Transcript generation completed successfully!")
                        print(f"📊 Total segments: {len(formatted_transcript)}")
                        print(f"📝 Summary length: {len(video_transcript.summary) if video_transcript.summary else 0} chars")

                        context = {
                            'form': form,
                            'transcript': formatted_transcript,
                            'video_id': video_id,
                            'summary': video_transcript.summary,
                            'video_transcript': video_transcript,
                        }

                        # Check if this is an AJAX request
                        is_ajax = (
                            request.headers.get('X-Requested-With') == 'XMLHttpRequest' or
                            request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest' or
                            'application/json' in request.headers.get('Accept', '')
                        )

                        print(f"🔍 AJAX check: X-Requested-With={request.headers.get('X-Requested-With')}")
                        print(f"🔍 AJAX check: HTTP_X_REQUESTED_WITH={request.META.get('HTTP_X_REQUESTED_WITH')}")
                        print(f"🔍 AJAX check: Accept={request.headers.get('Accept')}")
                        print(f"🔍 AJAX check: is_ajax={is_ajax}")

                        if is_ajax:
                            if DEBUG_MODE:
                                print(f"🔄 AJAX request detected, returning JSON response")

                            from django.http import JsonResponse
                            response = JsonResponse({
                                'success': True,
                                'transcript': formatted_transcript,
                                'summary': video_transcript.summary,
                                'video_id': video_id,
                                'total_segments': len(formatted_transcript)
                            })

                            # Add CORS headers for production
                            response['Access-Control-Allow-Origin'] = '*'
                            response['Access-Control-Allow-Methods'] = 'POST, GET, OPTIONS'
                            response['Access-Control-Allow-Headers'] = 'X-Requested-With, Content-Type'

                            return response

                        return render(request, 'transcript/transcript_generator.html', context)

                    else:
                        video_transcript.status = 'failed'
                        video_transcript.error_message = 'Could not extract transcript from this video'
                        video_transcript.save()
                        messages.error(request, 'Could not extract transcript from this video. The video might not have captions available.')

                else:
                    print(f"📋 Using existing transcript...")
                    # Use existing transcript
                    formatted_transcript = []
                    segments = video_transcript.get_transcript_segments()
                    print(f"📊 Found {len(segments) if segments else 0} existing segments")

                    for segment in segments:
                        start_time = segment.get('start', 0)
                        text = segment.get('text', '')

                        minutes = int(start_time // 60)
                        seconds = int(start_time % 60)
                        timestamp = f"{minutes:02d}:{seconds:02d}"

                        formatted_transcript.append({
                            'timestamp': timestamp,
                            'text': text,
                            'start': start_time,
                        })

                    # Record usage for existing transcript
                    user_usage.increment_usage()

                    if DEBUG_MODE:
                        print(f"✅ Using existing transcript with {len(formatted_transcript)} segments")

                    # Check if this is an AJAX request for existing transcript
                    is_ajax = (
                        request.headers.get('X-Requested-With') == 'XMLHttpRequest' or
                        request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest' or
                        'application/json' in request.headers.get('Accept', '')
                    )

                    if is_ajax:
                        if DEBUG_MODE:
                            print(f"🔄 AJAX request for existing transcript, returning JSON response")

                        from django.http import JsonResponse
                        response = JsonResponse({
                            'success': True,
                            'transcript': formatted_transcript,
                            'summary': video_transcript.summary,
                            'video_id': video_id,
                            'total_segments': len(formatted_transcript)
                        })

                        # Add CORS headers for production
                        response['Access-Control-Allow-Origin'] = '*'
                        response['Access-Control-Allow-Methods'] = 'POST, GET, OPTIONS'
                        response['Access-Control-Allow-Headers'] = 'X-Requested-With, Content-Type'

                        return response

                    context = {
                        'form': form,
                        'transcript': formatted_transcript,
                        'video_id': video_id,
                        'summary': video_transcript.summary,
                        'video_transcript': video_transcript,
                    }
                    return render(request, 'transcript/transcript_generator.html', context)

            except Exception as e:
                if DEBUG_MODE:
                    print(f"❌ Exception occurred: {str(e)}")
                    import traceback
                    print(f"❌ Traceback: {traceback.format_exc()}")

                messages.error(request, f'Error generating transcript: {str(e)}')

                # Check if this is an AJAX request for error handling
                is_ajax = (
                    request.headers.get('X-Requested-With') == 'XMLHttpRequest' or
                    request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest' or
                    'application/json' in request.headers.get('Accept', '')
                )

                if is_ajax:
                    from django.http import JsonResponse
                    response = JsonResponse({
                        'success': False,
                        'error': str(e),
                        'message': 'Error generating transcript'
                    })

                    # Add CORS headers for production
                    response['Access-Control-Allow-Origin'] = '*'
                    response['Access-Control-Allow-Methods'] = 'POST, GET, OPTIONS'
                    response['Access-Control-Allow-Headers'] = 'X-Requested-With, Content-Type'

                    return response

        return render(request, 'transcript/transcript_generator.html', {'form': form})

    def generate_ai_summary(self, transcript_text):
        """AI summary generate করে (placeholder)"""
        # This is a placeholder for AI summary generation
        # You can integrate with OpenAI, Google Gemini, or other AI services

        # Simple extractive summary for now
        if not transcript_text or len(transcript_text.strip()) < 100:
            return "Summary not available for short transcripts."

        # Clean transcript text
        clean_text = transcript_text.replace('\n', ' ').strip()
        sentences = [s.strip() for s in clean_text.split('. ') if s.strip()]

        # Filter out timestamp patterns and very short sentences
        meaningful_sentences = []
        for sentence in sentences:
            if (len(sentence) > 30 and
                not sentence.startswith('[') and
                not sentence.endswith(']') and
                ':' not in sentence[:10]):  # Remove timestamp patterns
                meaningful_sentences.append(sentence)

        if len(meaningful_sentences) > 5:
            # Take first few and some middle sentences for better summary
            summary_sentences = meaningful_sentences[:3] + meaningful_sentences[len(meaningful_sentences)//2:len(meaningful_sentences)//2+2]
            summary = '. '.join(summary_sentences)
            if not summary.endswith('.'):
                summary += '.'
            return summary
        elif meaningful_sentences:
            summary = '. '.join(meaningful_sentences[:3])
            if not summary.endswith('.'):
                summary += '.'
            return summary
        else:
            return transcript_text[:500] + '...' if len(transcript_text) > 500 else transcript_text


@csrf_exempt
@require_http_methods(["POST"])
def download_transcript(request):
    """ট্রান্সক্রিপ্ট ডাউনলোড করার জন্য"""
    try:
        data = json.loads(request.body)
        video_id = data.get('video_id')
        format_type = data.get('format', 'txt')

        video_transcript = get_object_or_404(VideoTranscript, video_id=video_id)

        if format_type == 'txt':
            content = video_transcript.transcript_text
            content_type = 'text/plain'
            filename = f"{video_id}_transcript.txt"
        elif format_type == 'json':
            content = json.dumps(video_transcript.transcript_data, indent=2)
            content_type = 'application/json'
            filename = f"{video_id}_transcript.json"
        elif format_type == 'srt':
            # Generate SRT format
            content = ""
            for i, segment in enumerate(video_transcript.get_transcript_segments(), 1):
                start_time = segment.get('start', 0)
                duration = segment.get('duration', 3)
                end_time = start_time + duration

                start_srt = format_time_srt(start_time)
                end_srt = format_time_srt(end_time)

                content += f"{i}\n{start_srt} --> {end_srt}\n{segment.get('text', '')}\n\n"

            content_type = 'text/plain'
            filename = f"{video_id}_transcript.srt"
        else:
            return JsonResponse({'error': 'Invalid format'}, status=400)

        response = HttpResponse(content, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def translate_content(request):
    """ট্রান্সক্রিপ্ট বা summary অনুবাদ করার জন্য"""
    try:
        data = json.loads(request.body)
        video_id = data.get('video_id')
        target_language = data.get('target_language')
        content_type = data.get('content_type', 'transcript')

        video_transcript = get_object_or_404(VideoTranscript, video_id=video_id)

        # Check usage limits
        ip_address = get_client_ip(request)
        user_usage, created = UserUsage.objects.get_or_create(
            user=request.user if request.user.is_authenticated else None,
            ip_address=ip_address
        )

        if not user_usage.can_make_request():
            return JsonResponse({'error': 'Daily limit exceeded'}, status=429)

        # Generate translation using YouTube Transcript API
        generator = YouTubeTranscriptGenerator()

        if content_type == 'transcript':
            translated_data = generator.translate_transcript(
                video_id,
                target_language,
                [video_transcript.language, 'en']
            )

            if translated_data:
                # Format for display
                formatted_transcript = []
                for segment in translated_data:
                    start_time = segment.get('start', 0)
                    text = segment.get('text', '')

                    minutes = int(start_time // 60)
                    seconds = int(start_time % 60)
                    timestamp = f"{minutes:02d}:{seconds:02d}"

                    formatted_transcript.append({
                        'timestamp': timestamp,
                        'text': text,
                        'start': start_time,
                    })

                user_usage.increment_usage()

                return JsonResponse({
                    'success': True,
                    'translated_content': formatted_transcript,
                    'target_language': target_language
                })
            else:
                return JsonResponse({'error': 'Translation failed'}, status=500)

        elif content_type == 'summary':
            # For summary translation, we would need a translation service
            # This is a placeholder
            return JsonResponse({'error': 'Summary translation not implemented yet'}, status=501)

        else:
            return JsonResponse({'error': 'Invalid content type'}, status=400)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def format_time_srt(seconds):
    """SRT ফরম্যাটের জন্য time format করে"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds % 1) * 1000)

    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"


@csrf_exempt
@require_http_methods(["POST"])
def regenerate_summary(request):
    """Summary পুনরায় generate করার জন্য"""
    try:
        data = json.loads(request.body)
        video_id = data.get('video_id')

        video_transcript = get_object_or_404(VideoTranscript, video_id=video_id)

        # Check usage limits
        ip_address = get_client_ip(request)
        user_usage, created = UserUsage.objects.get_or_create(
            user=request.user if request.user.is_authenticated else None,
            ip_address=ip_address
        )

        if not user_usage.can_make_request():
            return JsonResponse({'error': 'Daily limit exceeded'}, status=429)

        # Generate new summary
        view = TranscriptGeneratorView()
        new_summary = view.generate_ai_summary(video_transcript.transcript_text)

        video_transcript.summary = new_summary
        video_transcript.save()

        user_usage.increment_usage()

        return JsonResponse({
            'success': True,
            'summary': new_summary
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_transcript_status(request, video_id):
    """ট্রান্সক্রিপ্ট status check করার জন্য"""
    try:
        video_transcript = get_object_or_404(VideoTranscript, video_id=video_id)

        return JsonResponse({
            'status': video_transcript.status,
            'error_message': video_transcript.error_message,
            'created_at': video_transcript.created_at.isoformat(),
            'updated_at': video_transcript.updated_at.isoformat(),
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
