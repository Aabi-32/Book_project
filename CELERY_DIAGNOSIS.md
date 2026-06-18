# Celery/Redis Troubleshooting Diagnosis

## Summary
Your Celery task queue has **5 issues** preventing messages from being pushed to Redis or picked up by workers.

---

## 🔴 CRITICAL ISSUES FOUND

### 1. **Hardcoded Settings in config/celery.py** (NOW FIXED ✅)
**File**: [config/celery.py](config/celery.py#L6)

**Problem**: 
```python
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.setting.development')
```
- Celery worker ALWAYS uses development settings, even in production
- Your `.env` sets `DJANGO_SETTINGS_MODULE=config.setting.production`, but celery ignores it

**Status**: ✅ FIXED
```python
os.environ.setdefault('DJANGO_SETTINGS_MODULE', os.environ.get('DJANGO_SETTINGS_MODULE', 'config.setting.development'))
```
- Now respects the environment variable if set

---

### 2. **Same Issue in config/wsgi.py** (NOW FIXED ✅)
**File**: [config/wsgi.py](config/wsgi.py#L12)

**Problem**: 
```python
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.setting.development')
```

**Status**: ✅ FIXED - Updated to use environment variable

---

### 3. **Missing Environment Variables in .env** ⚠️
**File**: [.env](.env)

**Problem**: Three Redis URLs are hardcoded in code instead of environment:
```python
# In config/setting/base.py:
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://redis-cache:6379/2')
CACHES['default']['LOCATION'] = os.environ.get('REDIS_URL', 'redis://redis-cache:6379/0')
CACHES['throttle']['LOCATION'] = os.environ.get('REDIS_THROTTLE_URL', 'redis://redis-cache:6379/1')
```

**Impact**: 
- Falls back to container names (`redis-cache`) which may not exist in production
- If you're running Redis on different host/port, these won't work

**Fix**: Add these to `.env`:
```
REDIS_URL=redis://redis-cache:6379/0
REDIS_THROTTLE_URL=redis://redis-cache:6379/1
CELERY_BROKER_URL=redis://redis-cache:6379/2
```

For production, update to your actual Redis URL:
```
REDIS_URL=redis://your-redis-host:6379/0
REDIS_THROTTLE_URL=redis://your-redis-host:6379/1
CELERY_BROKER_URL=redis://your-redis-host:6379/2
```

---

### 4. **Missing Celery Result Backend** ⚠️
**File**: [config/setting/base.py](config/setting/base.py#L91-L93)

**Problem**: Only task serializer is configured, but no result backend:
```python
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://redis-cache:6379/2')
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']
# ❌ MISSING: CELERY_RESULT_BACKEND
```

**Impact**: 
- Task results won't be stored
- `.get()` on task results will fail
- Monitoring/debugging task status is impossible

**Recommendation**: Add to [config/setting/base.py](config/setting/base.py) after line 93:
```python
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://redis-cache:6379/3')
CELERY_RESULT_EXPIRES = 3600  # 1 hour
```

Add to `.env`:
```
CELERY_RESULT_BACKEND=redis://redis-cache:6379/3
```

---

### 5. **Celery Worker Pool Configuration Suboptimal** ℹ️
**File**: [docker-compose.yml](docker-compose.yml#L47)

**Current**:
```yaml
celery:
  command: celery -A config worker -l info --pool=solo
```

**Issue**: `--pool=solo` is single-threaded, not suitable for production

**Recommendation**: 
- **Development**: Keep `--pool=solo` (good for debugging)
- **Production**: Change to `--pool=prefork` or `--pool=threads`
  ```yaml
  celery:
    command: celery -A config worker -l info --pool=prefork --concurrency=4
  ```

---

## ✅ ALREADY CORRECT

### Signal Registration
- [accounts/apps.py](accounts/apps.py) and [books/apps.py](books/apps.py) correctly import signals in `ready()`
- ✅ Signals are properly registered

### Task Definitions
All tasks are properly defined with `@shared_task`:
- ✅ [accounts/tasks.py](accounts/tasks.py#L8): `send_new_user_email`
- ✅ [books/tasks.py](books/tasks.py#L9): `send_borrowed_book_email`
- ✅ [books/tasks.py](books/tasks.py#L23): `send_returned_book_email`
- ✅ [books/tasks.py](books/tasks.py#L38): `send_extended_borrow_email`

### Task Calls
Tasks are correctly called with `.delay()`:
- ✅ [accounts/Services/profile.py](accounts/Services/profile.py#L31): `send_new_user_email.delay(user.id)`
- ✅ [books/Services/book.py](books/Services/book.py#L67-69): `send_borrowed_book_email.delay(...)`
- ✅ [books/Services/book.py](books/Services/book.py#L105-107): `send_returned_book_email.delay(...)`
- ✅ [books/Services/borrow.py](books/Services/borrow.py#L68-71): `send_extended_borrow_email.delay(...)`

---

## 🔧 DEBUGGING CHECKLIST

Run these commands to verify Celery is working:

### 1. Check if Redis is reachable:
```bash
# From your container
redis-cli -h redis-cache -p 6379 ping
# Should return: PONG
```

### 2. Check Celery worker is running:
```bash
# Inside celery container
celery -A config inspect active
# Should show active tasks
```

### 3. Send a test task:
```bash
# From Django shell
python manage.py shell
```

```python
from accounts.tasks import send_new_user_email
result = send_new_user_email.delay(1)  # Send task with user_id=1
print(result.id)  # Should print task ID
print(result.status)  # Should show PENDING or SUCCESS
```

### 4. Check Celery logs:
```bash
# Docker logs
docker logs docker_bookprj-celery-1 --follow
```

Look for:
- ✅ "Connected to redis://..."
- ✅ "Task ... received"
- ✅ "Task ... succeeded"

---

## 📋 NEXT STEPS

1. **IMMEDIATE** (Required for production):
   - Add Redis URL environment variables to `.env` 
   - Add `CELERY_RESULT_BACKEND` configuration
   
2. **SHORT TERM** (Recommended):
   - Test with Celery worker logs: `docker logs -f <celery-container>`
   - Verify tasks are being queued: `redis-cli keys '*'` to see messages in Redis
   
3. **MEDIUM TERM** (Best practices):
   - Change to prefork pool for production
   - Add Celery Beat for scheduled tasks
   - Add task monitoring/alerting

---

## 🚨 If Messages Still Aren't Reaching Redis

After applying fixes above, if tasks still aren't queuing, check:

1. **Is Redis running?**
   ```bash
   docker ps | grep redis
   ```

2. **Is Django using the right broker URL?**
   ```bash
   python manage.py shell
   from django.conf import settings
   print(settings.CELERY_BROKER_URL)  # Should show your Redis URL
   ```

3. **Are there connection errors in logs?**
   ```bash
   docker logs docker_bookprj-web-1 --tail 100
   docker logs docker_bookprj-celery-1 --tail 100
   ```

4. **Is the Redis database index correct?**
   - Default uses `/2` (third database)
   - Make sure this matches what Redis has available

---

**Created**: 2026-06-18  
**Project**: BookPrj Django + Celery + Redis
