from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json


class VideoTranscript(models.Model):
    """YouTube ভিডিও ট্রান্সক্রিপ্ট মডেল"""

    video_id = models.CharField(max_length=20, unique=True, db_index=True)
    video_url = models.URLField()
    title = models.CharField(max_length=500, blank=True)
    duration = models.IntegerField(null=True, blank=True)  # seconds

    # Transcript data
    transcript_data = models.JSONField(default=list)
    transcript_text = models.TextField(blank=True)
    language = models.CharField(max_length=10, default='en')

    # AI Summary
    summary = models.TextField(blank=True)
    summary_language = models.CharField(max_length=10, default='en')

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    view_count = models.IntegerField(default=0)

    # Status
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['video_id']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.video_id} - {self.title[:50]}"

    def get_transcript_segments(self):
        """ট্রান্সক্রিপ্ট segments return করে"""
        if isinstance(self.transcript_data, str):
            try:
                return json.loads(self.transcript_data)
            except:
                return []
        return self.transcript_data or []

    def get_formatted_duration(self):
        """Duration কে human readable format এ return করে"""
        if not self.duration:
            return "Unknown"

        hours = self.duration // 3600
        minutes = (self.duration % 3600) // 60
        seconds = self.duration % 60

        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"


class TranscriptRequest(models.Model):
    """ট্রান্সক্রিপ্ট রিকোয়েস্ট ট্র্যাকিং"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    video_transcript = models.ForeignKey(VideoTranscript, on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)

    # Request details
    requested_language = models.CharField(max_length=10, default='en')
    translation_requested = models.BooleanField(default=False)
    target_language = models.CharField(max_length=10, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Request for {self.video_transcript.video_id} at {self.created_at}"


class UserUsage(models.Model):
    """ইউজার usage tracking"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    # Usage limits
    daily_requests = models.IntegerField(default=0)
    monthly_requests = models.IntegerField(default=0)
    total_requests = models.IntegerField(default=0)

    # Timestamps
    last_request_date = models.DateField(null=True, blank=True)
    last_request_time = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'ip_address']

    def __str__(self):
        if self.user:
            return f"Usage for {self.user.username}"
        return f"Usage for IP {self.ip_address}"

    def reset_daily_count_if_needed(self):
        """প্রয়োজনে daily count reset করে"""
        today = timezone.now().date()
        if self.last_request_date != today:
            self.daily_requests = 0
            self.last_request_date = today
            self.save()

    def can_make_request(self):
        """ইউজার request করতে পারবে কিনা check করে"""
        self.reset_daily_count_if_needed()

        # Free users: 5 requests per day
        if not self.user or not self.user.is_authenticated:
            return self.daily_requests < 5

        # Registered users: 50 requests per day
        return self.daily_requests < 50

    def increment_usage(self):
        """Usage count বাড়ায়"""
        self.reset_daily_count_if_needed()
        self.daily_requests += 1
        self.total_requests += 1
        self.last_request_time = timezone.now()
        self.save()
