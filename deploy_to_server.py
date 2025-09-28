#!/usr/bin/env python3
"""
Deploy to Server Script
Run this script on your production server after uploading the code
"""

import os
import sys
import subprocess
import django

def setup_django():
    """Setup Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tubescript_ai.settings')
    django.setup()

def test_proxy_connection():
    """Test proxy connection"""
    print("🧪 Testing proxy connection...")
    
    try:
        import requests
        
        proxy_config = {
            'proxy_username': 'pclffufy',
            'proxy_password': '0tmsp6ud1whi',
            'proxy_host': '142.111.48.253',
            'proxy_port': '7030'
        }
        
        proxy_url = f"http://{proxy_config['proxy_username']}:{proxy_config['proxy_password']}@{proxy_config['proxy_host']}:{proxy_config['proxy_port']}/"
        
        response = requests.get(
            "https://httpbin.org/ip",
            proxies={
                "http": proxy_url,
                "https": proxy_url
            },
            timeout=10
        )
        
        print(f"   ✅ Proxy connection successful")
        print(f"   📍 Proxy IP: {response.json().get('origin', 'unknown')}")
        return True
        
    except Exception as e:
        print(f"   ❌ Proxy connection failed: {e}")
        return False

def test_youtube_api():
    """Test YouTube API with proxy"""
    print("🧪 Testing YouTube API with proxy...")
    
    try:
        import requests
        from youtube_transcript_api import YouTubeTranscriptApi
        
        proxy_config = {
            'proxy_username': 'pclffufy',
            'proxy_password': '0tmsp6ud1whi',
            'proxy_host': '142.111.48.253',
            'proxy_port': '7030'
        }
        
        proxy_url = f"http://{proxy_config['proxy_username']}:{proxy_config['proxy_password']}@{proxy_config['proxy_host']}:{proxy_config['proxy_port']}/"
        
        # Monkey patch requests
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
            api = YouTubeTranscriptApi()
            transcript = api.fetch('ddq8JIMhz7c', languages=['en'])
            
            print(f"   ✅ YouTube API successful")
            print(f"   📝 Transcript segments: {len(transcript) if transcript else 0}")
            
            if transcript and len(transcript) > 0:
                return True
            else:
                print(f"   ❌ No transcript data")
                return False
                
        finally:
            # Restore original methods
            requests.get = original_get
            requests.post = original_post
            
    except Exception as e:
        print(f"   ❌ YouTube API failed: {e}")
        return False

def update_settings():
    """Update settings for production"""
    print("🔧 Updating settings for production...")

    try:
        # Set environment variable
        os.environ['DJANGO_ENV'] = 'production'
        print("   ✅ DJANGO_ENV=production set")

        # Update settings file
        settings_path = 'tubescript_ai/settings.py'

        if os.path.exists(settings_path):
            with open(settings_path, 'r') as f:
                content = f.read()

            # Ensure proxy is enabled
            if "'enabled': False" in content:
                content = content.replace("'enabled': False", "'enabled': True")
                print("   ✅ Proxy enabled in settings")

            # Force production detection by updating IS_PRODUCTION logic
            if "IS_PRODUCTION = (" in content and "Force production mode" not in content:
                old_logic = """IS_PRODUCTION = (
    os.environ.get('DJANGO_ENV') == 'production' or
    'youtubesummarypro.com' in str(ALLOWED_HOSTS) or
    os.environ.get('SERVER_NAME') == 'youtubesummarypro.com' or
    not DEBUG
)

# Force enable proxy for youtubesummarypro.com domain
if 'youtubesummarypro.com' in str(ALLOWED_HOSTS):
    IS_PRODUCTION = True"""

                new_logic = """# Force production mode for deployment
IS_PRODUCTION = True

# Original logic (commented out for production)
# IS_PRODUCTION = (
#     os.environ.get('DJANGO_ENV') == 'production' or
#     'youtubesummarypro.com' in str(ALLOWED_HOSTS) or
#     os.environ.get('SERVER_NAME') == 'youtubesummarypro.com' or
#     not DEBUG
# )

# Force enable proxy for youtubesummarypro.com domain
if 'youtubesummarypro.com' in str(ALLOWED_HOSTS):
    IS_PRODUCTION = True"""

                content = content.replace(old_logic, new_logic)
                print("   ✅ Production mode forced in settings")

            with open(settings_path, 'w') as f:
                f.write(content)

            print("   ✅ Settings updated")
            return True
        else:
            print("   ❌ Settings file not found")
            return False

    except Exception as e:
        print(f"   ❌ Settings update failed: {e}")
        return False

def run_migrations():
    """Run database migrations"""
    print("🗄️ Running database migrations...")
    
    try:
        result = subprocess.run(['python', 'manage.py', 'migrate'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("   ✅ Migrations completed")
            return True
        else:
            print(f"   ❌ Migration failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Migration error: {e}")
        return False

def collect_static():
    """Collect static files"""
    print("📁 Collecting static files...")
    
    try:
        result = subprocess.run(['python', 'manage.py', 'collectstatic', '--noinput'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("   ✅ Static files collected")
            return True
        else:
            print(f"   ❌ Static collection failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Static collection error: {e}")
        return False

def test_django_app():
    """Test Django application"""
    print("🧪 Testing Django application...")
    
    try:
        setup_django()
        
        from transcript.views import transcript_generator_view
        from django.test import RequestFactory
        
        factory = RequestFactory()
        request = factory.get('/')
        request.META['HTTP_HOST'] = 'youtubesummarypro.com'
        
        # Test view
        response = transcript_generator_view(request)
        
        if response.status_code == 200:
            print("   ✅ Django app working")
            return True
        else:
            print(f"   ❌ Django app error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Django test failed: {e}")
        return False

def main():
    print("🚀 TubeScript AI - Production Deployment")
    print("=" * 60)
    
    steps = [
        ("Update Settings", update_settings),
        ("Test Proxy Connection", test_proxy_connection),
        ("Test YouTube API", test_youtube_api),
        ("Run Migrations", run_migrations),
        ("Collect Static Files", collect_static),
        ("Test Django App", test_django_app)
    ]
    
    results = {}
    
    for step_name, step_func in steps:
        print(f"\n{step_name}:")
        try:
            result = step_func()
            results[step_name] = result
        except Exception as e:
            print(f"   ❌ {step_name} failed: {e}")
            results[step_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 DEPLOYMENT SUMMARY")
    print("=" * 60)
    
    for step_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{step_name:20} : {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 Deployment completed successfully!")
        print("🌐 Your TubeScript AI is ready for production!")
        print("\n📝 Next steps:")
        print("   1. Restart your web server (Apache/Nginx)")
        print("   2. Test the application in browser")
        print("   3. Monitor server logs for any issues")
    else:
        print("\n❌ Deployment has issues!")
        print("🔧 Please fix the failed steps and try again.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
