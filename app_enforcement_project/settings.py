from pathlib import Path
import os
from dotenv import load_dotenv
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env') 

TEXTLINK_API_KEY = os.getenv('TEXTLINK_API_KEY')

DETECTOR_API_KEY = os.getenv('DETECTOR_API_KEY', '')
LTMS_SUPABASE_URL = os.getenv('LTMS_SUPABASE_URL', '')
LTMS_SERVICE_ROLE_KEY = os.getenv('LTMS_SERVICE_ROLE_KEY', '')


PLATE_RECOGNIZER_TOKEN = os.getenv('PLATE_RECOGNIZER_TOKEN', '')

# Media files (uploads)
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = ['*']

PARKING_LIMIT_SECONDS = int(os.getenv('PARKING_LIMIT_SECONDS', '0'))
DUPLICATE_WINDOW_MINUTES = int(os.getenv('DUPLICATE_WINDOW_MINUTES', '10'))
COOLDOWN_CONFIRMED_HOURS = int(os.getenv('COOLDOWN_CONFIRMED_HOURS', '1'))
COOLDOWN_DECLINED_HOURS = int(os.getenv('COOLDOWN_DECLINED_HOURS', '1'))

# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
     # Our custom packages
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
    'storages',
    
    # Our app
    'app_enforcement_api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'app_enforcement_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'app_enforcement_project.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': dj_database_url.parse(
        os.getenv('DATABASE_URL'),
        conn_max_age=600,
        ssl_require=True,
    )
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Manila'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

# ─────────────────────────────────────────
# MEDIA STORAGE (Supabase Storage via S3)
# ─────────────────────────────────────────
# Render's disk is temporary, so uploads go to Supabase instead.
# If the keys are not set (e.g. local development), files are saved
# in the local MEDIA_ROOT folder as before.
SUPABASE_S3_KEY_ID = os.getenv('SUPABASE_S3_KEY_ID', '')
SUPABASE_S3_SECRET = os.getenv('SUPABASE_S3_SECRET', '')
SUPABASE_S3_ENDPOINT = os.getenv('SUPABASE_S3_ENDPOINT', '')
SUPABASE_S3_REGION = os.getenv('SUPABASE_S3_REGION', 'ap-southeast-2')
SUPABASE_PROJECT_REF = os.getenv('SUPABASE_PROJECT_REF', 'wzfbikwujbjwgtxosrxv')
SUPABASE_BUCKET = os.getenv('SUPABASE_BUCKET', 'media')

USE_SUPABASE_STORAGE = bool(
    SUPABASE_S3_KEY_ID and SUPABASE_S3_SECRET and SUPABASE_S3_ENDPOINT
)

if USE_SUPABASE_STORAGE:
    AWS_ACCESS_KEY_ID = SUPABASE_S3_KEY_ID
    AWS_SECRET_ACCESS_KEY = SUPABASE_S3_SECRET
    AWS_STORAGE_BUCKET_NAME = SUPABASE_BUCKET
    AWS_S3_ENDPOINT_URL = SUPABASE_S3_ENDPOINT
    AWS_S3_REGION_NAME = SUPABASE_S3_REGION
    AWS_S3_ADDRESSING_STYLE = 'path'
    AWS_S3_SIGNATURE_VERSION = 's3v4'
    AWS_QUERYSTRING_AUTH = False      # public bucket, plain URLs
    AWS_S3_FILE_OVERWRITE = False     # never overwrite a file with the same name
    AWS_DEFAULT_ACL = None

    # Public URL the browser uses to load the photos
    AWS_S3_CUSTOM_DOMAIN = (
        f'{SUPABASE_PROJECT_REF}.supabase.co/storage/v1/object/public/{SUPABASE_BUCKET}'
    )

    STORAGES = {
        'default': {'BACKEND': 'storages.backends.s3.S3Storage'},
        'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
    }
else:
    STORAGES = {
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
    }

# ─────────────────────────────────────────
# CORS SETTINGS
# ─────────────────────────────────────────

# Allow Flutter app (emulator + physical device) to connect
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://10.0.2.2:8000",   # Android Emulator
    "http://localhost:8000",
]

# For development only — allows ALL origins (remove in production)
CORS_ALLOW_ALL_ORIGINS = True

# Allow these HTTP methods
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# Allow these headers from Flutter
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'origin',
    'x-csrftoken',
    'x-requested-with',
    'x-detector-key',
]

# ─────────────────────────────────────────
# REST FRAMEWORK SETTINGS
# ─────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '30/minute',
        'user': '120/minute',
    },
}

# ─── DEPLOYMENT (HTTPS behind Render's proxy) ───
CSRF_TRUSTED_ORIGINS = ['https://*.onrender.com']
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
