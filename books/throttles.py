from django.core.cache import caches
from rest_framework.throttling import UserRateThrottle , AnonRateThrottle

class CustomAnonRateThrottle(AnonRateThrottle):
    cache = caches['throttle']

class CustomUserRateThrottle(UserRateThrottle):
    cache = caches['throttle']    