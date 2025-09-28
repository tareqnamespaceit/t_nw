from django.urls import path
from . import views

app_name = 'transcript'

urlpatterns = [
    # Main transcript generator page
    path('', views.TranscriptGeneratorView.as_view(), name='generator'),
    
    # API endpoints
    path('download-transcript/', views.download_transcript, name='download_transcript'),
    path('translate-content/', views.translate_content, name='translate_content'),
    path('regenerate-summary/', views.regenerate_summary, name='regenerate_summary'),
    path('status/<str:video_id>/', views.get_transcript_status, name='transcript_status'),
]
