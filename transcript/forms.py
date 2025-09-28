from django import forms
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
import re


class YouTubeTranscriptForm(forms.Form):
    """YouTube ট্রান্সক্রিপ্ট জেনারেশনের জন্য ফর্ম"""
    
    youtube_url = forms.URLField(
        label='YouTube Video URL',
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter the YouTube video link, for example: https://www.youtube.com/watch?v=example',
            'required': True,
        }),
        help_text='Enter a valid YouTube video URL'
    )
    
    language = forms.ChoiceField(
        label='Preferred Language',
        choices=[
            ('en', 'English'),
            ('bn', 'Bengali'),
            ('hi', 'Hindi'),
            ('es', 'Spanish'),
            ('fr', 'French'),
            ('de', 'German'),
            ('ja', 'Japanese'),
            ('ko', 'Korean'),
            ('zh', 'Chinese (Simplified)'),
            ('zh-tw', 'Chinese (Traditional)'),
            ('ar', 'Arabic'),
            ('ru', 'Russian'),
            ('pt', 'Portuguese'),
            ('it', 'Italian'),
            ('tr', 'Turkish'),
            ('th', 'Thai'),
            ('vi', 'Vietnamese'),
            ('id', 'Indonesian'),
            ('ms', 'Malay'),
            ('tl', 'Filipino'),
            ('ur', 'Urdu'),
            ('ta', 'Tamil'),
            ('te', 'Telugu'),
            ('ml', 'Malayalam'),
            ('kn', 'Kannada'),
            ('gu', 'Gujarati'),
            ('mr', 'Marathi'),
            ('pa', 'Punjabi'),
            ('or', 'Odia'),
            ('ne', 'Nepali'),
            ('si', 'Sinhala'),
            ('my', 'Myanmar'),
            ('km', 'Khmer'),
            ('lo', 'Lao'),
            ('ka', 'Georgian'),
            ('am', 'Amharic'),
            ('sw', 'Swahili'),
            ('af', 'Afrikaans'),
            ('sq', 'Albanian'),
            ('az', 'Azerbaijani'),
            ('be', 'Belarusian'),
            ('bs', 'Bosnian'),
            ('bg', 'Bulgarian'),
            ('ca', 'Catalan'),
            ('hr', 'Croatian'),
            ('cs', 'Czech'),
            ('da', 'Danish'),
            ('nl', 'Dutch'),
            ('et', 'Estonian'),
            ('fi', 'Finnish'),
            ('gl', 'Galician'),
            ('el', 'Greek'),
            ('he', 'Hebrew'),
            ('hu', 'Hungarian'),
            ('is', 'Icelandic'),
            ('ga', 'Irish'),
            ('lv', 'Latvian'),
            ('lt', 'Lithuanian'),
            ('lb', 'Luxembourgish'),
            ('mk', 'Macedonian'),
            ('mt', 'Maltese'),
            ('no', 'Norwegian'),
            ('pl', 'Polish'),
            ('ro', 'Romanian'),
            ('sr', 'Serbian'),
            ('sk', 'Slovak'),
            ('sl', 'Slovenian'),
            ('sv', 'Swedish'),
            ('cy', 'Welsh'),
            ('uz', 'Uzbek'),
            ('fa', 'Persian'),
            ('ceb', 'Cebuano'),
            ('haw', 'Hawaiian'),
            ('mg', 'Malagasy'),
            ('mi', 'Maori'),
            ('sm', 'Samoan'),
        ],
        initial='en',
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    generate_summary = forms.BooleanField(
        label='Generate AI Summary',
        initial=True,
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    def clean_youtube_url(self):
        """YouTube URL validation"""
        url = self.cleaned_data.get('youtube_url')
        
        if not url:
            raise ValidationError('YouTube URL is required.')
        
        # YouTube URL patterns
        youtube_patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
        ]
        
        video_id = None
        for pattern in youtube_patterns:
            match = re.search(pattern, url)
            if match:
                video_id = match.group(1)
                break
        
        if not video_id:
            raise ValidationError('Please enter a valid YouTube video URL.')
        
        # Store video_id for later use
        self.video_id = video_id
        return url
    
    def get_video_id(self):
        """Video ID return করে"""
        return getattr(self, 'video_id', None)


class TranslationForm(forms.Form):
    """ট্রান্সক্রিপ্ট অনুবাদের জন্য ফর্ম"""
    
    target_language = forms.ChoiceField(
        label='Target Language',
        choices=[
            ('en', 'English'),
            ('bn', 'Bengali'),
            ('hi', 'Hindi'),
            ('es', 'Spanish'),
            ('fr', 'French'),
            ('de', 'German'),
            ('ja', 'Japanese'),
            ('ko', 'Korean'),
            ('zh', 'Chinese (Simplified)'),
            ('zh-tw', 'Chinese (Traditional)'),
            ('ar', 'Arabic'),
            ('ru', 'Russian'),
            ('pt', 'Portuguese'),
            ('it', 'Italian'),
            ('tr', 'Turkish'),
            ('th', 'Thai'),
            ('vi', 'Vietnamese'),
            ('id', 'Indonesian'),
            ('ms', 'Malay'),
            ('tl', 'Filipino'),
            ('ur', 'Urdu'),
            ('ta', 'Tamil'),
            ('te', 'Telugu'),
            ('ml', 'Malayalam'),
            ('kn', 'Kannada'),
            ('gu', 'Gujarati'),
            ('mr', 'Marathi'),
            ('pa', 'Punjabi'),
            ('or', 'Odia'),
            ('ne', 'Nepali'),
            ('si', 'Sinhala'),
            ('my', 'Myanmar'),
            ('km', 'Khmer'),
            ('lo', 'Lao'),
            ('ka', 'Georgian'),
            ('am', 'Amharic'),
            ('sw', 'Swahili'),
            ('af', 'Afrikaans'),
            ('sq', 'Albanian'),
            ('az', 'Azerbaijani'),
            ('be', 'Belarusian'),
            ('bs', 'Bosnian'),
            ('bg', 'Bulgarian'),
            ('ca', 'Catalan'),
            ('hr', 'Croatian'),
            ('cs', 'Czech'),
            ('da', 'Danish'),
            ('nl', 'Dutch'),
            ('et', 'Estonian'),
            ('fi', 'Finnish'),
            ('gl', 'Galician'),
            ('el', 'Greek'),
            ('he', 'Hebrew'),
            ('hu', 'Hungarian'),
            ('is', 'Icelandic'),
            ('ga', 'Irish'),
            ('lv', 'Latvian'),
            ('lt', 'Lithuanian'),
            ('lb', 'Luxembourgish'),
            ('mk', 'Macedonian'),
            ('mt', 'Maltese'),
            ('no', 'Norwegian'),
            ('pl', 'Polish'),
            ('ro', 'Romanian'),
            ('sr', 'Serbian'),
            ('sk', 'Slovak'),
            ('sl', 'Slovenian'),
            ('sv', 'Swedish'),
            ('cy', 'Welsh'),
            ('uz', 'Uzbek'),
            ('fa', 'Persian'),
            ('ceb', 'Cebuano'),
            ('haw', 'Hawaiian'),
            ('mg', 'Malagasy'),
            ('mi', 'Maori'),
            ('sm', 'Samoan'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    content_type = forms.ChoiceField(
        label='Content Type',
        choices=[
            ('transcript', 'Transcript'),
            ('summary', 'Summary'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class FeedbackForm(forms.Form):
    """ইউজার feedback এর জন্য ফর্ম"""
    
    RATING_CHOICES = [
        (5, 'Excellent'),
        (4, 'Good'),
        (3, 'Average'),
        (2, 'Poor'),
        (1, 'Very Poor'),
    ]
    
    rating = forms.ChoiceField(
        label='Rating',
        choices=RATING_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    feedback_text = forms.CharField(
        label='Feedback',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Please share your feedback about the transcript quality and our service...'
        }),
        required=False
    )
    
    email = forms.EmailField(
        label='Email (Optional)',
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your@email.com'
        })
    )
