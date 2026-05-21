# config/logging_config.py
"""
STANDALONE LOGGING CONFIGURATION FOR BOOKPRJ
=============================================

TECHNICAL ARCHITECTURE:
- This file defines how Django logs are handled across the entire application
- Connection: settings.py imports this dict and assigns it to LOGGING = LOGGING_CONFIG
- Python's logging module reads this configuration at Django startup
- All loggers, handlers, and formatters are centralized here for easy expansion

LOG FLOW:
1. Logger (e.g., logger = logging.getLogger(__name__)) → emits log message
2. Logger checks LOG LEVEL (is message important enough?)
3. Logger passes to Handler(s) (where should this message go?)
4. Handler applies Formatter (how should message be formatted?)
5. Handler outputs to destination (console, file, etc.)

KEY CONCEPTS:
- LEVEL: Severity filter (DEBUG < INFO < WARNING < ERROR < CRITICAL)
- PROPAGATE: If True, messages bubble up to parent loggers (useful for hierarchy)
- HANDLERS: List of destinations where logs are sent
- FORMATTERS: String templates that define log message structure
"""

import os
from pathlib import Path

# Get BASE_DIR from settings context (settings.py will have access to this)
BASE_DIR = Path(__file__).resolve().parent.parent



FORMATTERS = {
    # VERBOSE: Full detailed format with all metadata
    # Used for: File logging (need complete context for debugging)
    'verbose': {
        'format': (
            '[%(asctime)s] '  # Timestamp: 2026-05-20 14:23:45,123
            '%(levelname)s '  # Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
            '%(name)s '       # Logger name: celery, books.tasks, etc.
            '%(module)s:%(lineno)d '  # Python file: models.py:42
            '- %(message)s'   # Actual log message content
        ),
        # Timestamp format: Year-Month-Day Hour:Minute:Second
        'datefmt': '%Y-%m-%d %H:%M:%S',
    },
    
    # SIMPLE: Minimal format for console (easier to read)
    # Used for: Console/terminal output (developers don't need all details)
    'simple': {
        'format': (
            '%(levelname)s '  # Just the severity level
            '%(name)s '       # Which module/app
            '- %(message)s'   # The actual message
        ),
        'datefmt': '%H:%M:%S',  # Only time, no date
    },
    
    # JSON: Machine-readable format for log aggregation systems
    # Used for: Production environments (sent to ELK Stack, Splunk, etc.)
    'json': {
        '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',  # Use JSON formatter class
        'format': '%(timestamp)s %(level)s %(name)s %(message)s'
    },
}




HANDLERS = {
    # CONSOLE HANDLER: Output to terminal/stdout
    # Purpose: Real-time visibility during development
    # Log Level: INFO and above (hide DEBUG noise in console)
    'console': {
        'level': 'INFO',                    # Minimum severity to display
        'class': 'logging.StreamHandler',   # Python stdlib console handler
        'formatter': 'simple',              # Use the 'simple' formatter defined above
        'stream': 'ext://sys.stdout',       # Output to standard output (terminal)
    },
    
    # FILE HANDLER: Write logs to rotating file
    # Purpose: Persistent record for later analysis
    # Log Level: DEBUG and above (capture everything in file)
    'file': {
        'level': 'DEBUG',                                    # Capture all messages
        'class': 'logging.handlers.RotatingFileHandler',    # Rotates when file gets too big
        'filename': os.path.join(BASE_DIR, 'logs', 'app.log'),  # Path: BookPrj/logs/app.log
        'maxBytes': 1024 * 1024 * 10,      # Rotate when file reaches 10MB
        'backupCount': 5,                  # Keep 5 backup files (app.log.1, .2, .3, etc.)
        'formatter': 'verbose',            # Use detailed formatter for files
        'encoding': 'utf-8',               # UTF-8 encoding for special characters
    },
    
    # CELERY TASK HANDLER: Dedicated file for async task logging
    # Purpose: Track Celery task execution, retries, and failures
    # Location: BookPrj/logs/celery.log
    'celery_file': {
        'level': 'DEBUG',
        'class': 'logging.handlers.RotatingFileHandler',
        'filename': os.path.join(BASE_DIR, 'logs', 'celery.log'),
        'maxBytes': 1024 * 1024 * 10,
        'backupCount': 5,
        'formatter': 'verbose',
        'encoding': 'utf-8',
    },
    
    # BOOKS APP HANDLER: Dedicated file for books app operations
    # Purpose: Isolate book/borrow/author operations logging
    # Location: BookPrj/logs/books.log
    'books_file': {
        'level': 'DEBUG',
        'class': 'logging.handlers.RotatingFileHandler',
        'filename': os.path.join(BASE_DIR, 'logs', 'books.log'),
        'maxBytes': 1024 * 1024 * 10,
        'backupCount': 5,
        'formatter': 'verbose',
        'encoding': 'utf-8',
    },
    
    # ACCOUNTS APP HANDLER: Dedicated file for user authentication/registration
    # Purpose: Track user signals, registration, password resets
    # Location: BookPrj/logs/accounts.log
    'accounts_file': {
        'level': 'DEBUG',
        'class': 'logging.handlers.RotatingFileHandler',
        'filename': os.path.join(BASE_DIR, 'logs', 'accounts.log'),
        'maxBytes': 1024 * 1024 * 10,
        'backupCount': 5,
        'formatter': 'verbose',
        'encoding': 'utf-8',
    },
}




LOGGERS = {
    # ROOT LOGGER: Catches all logs not matched by specific loggers
    # This is the fallback for any logger that doesn't have explicit config
    'root': {
        'level': 'DEBUG',                           # Process all DEBUG and above
        'handlers': ['console', 'file'],            # Send to both console and file
        'propagate': False,                         # Don't pass to parent (none exists)
    },
    
    # CELERY TASKS LOGGER: Specifically for async tasks
    # Usage: logger = logging.getLogger('celery')
    # Location: Any Celery task (@shared_task, @app.task)
    'celery': {
        'level': 'DEBUG',
        'handlers': ['console', 'celery_file'],    # Console + dedicated Celery file
        'propagate': False,                         # Don't bubble to root logger
    },
    
    # BOOKS APP LOGGER: All book-related operations
    # Usage: logger = logging.getLogger('books') in books/tasks.py, books/services/
    # Captures: Borrow operations, book updates, signals
    'books': {
        'level': 'DEBUG',
        'handlers': ['console', 'books_file'],     # Console + dedicated books file
        'propagate': False,                         # Isolated from root logger
    },
    
    # CELERY.TASKS LOGGER: Specific namespace for Celery tasks
    # Usage: logger = logging.getLogger('celery.tasks') in books/tasks.py
    # Purpose: More granular control if needed
    'celery.tasks': {
        'level': 'DEBUG',
        'handlers': ['celery_file'],                # Only to Celery file (not console spam)
        'propagate': False,                         # Don't bubble up
    },
    
    # BOOKS.SERVICES LOGGER: Business logic layer logging
    # Usage: logger = logging.getLogger('books.services') in books/Services/
    # Captures: Complex business logic, validations, errors
    'books.services': {
        'level': 'DEBUG',
        'handlers': ['console', 'books_file'],
        'propagate': False,
    },
    
    # ACCOUNTS LOGGER: User/authentication operations
    # Usage: logger = logging.getLogger('accounts') in accounts/signals.py
    # Captures: User registration, password resets, profile updates
    'accounts': {
        'level': 'DEBUG',
        'handlers': ['console', 'accounts_file'],
        'propagate': False,
    },
    
    # DJANGO LOGGER: Django framework internals
    # WARNING: Set to WARNING to reduce noise from Django's own logging
    # At INFO level, you'd see every database query, migration, etc.
    'django': {
        'level': 'WARNING',                         # Ignore DEBUG/INFO from Django
        'handlers': ['console', 'file'],            # But capture WARNINGS and above
        'propagate': False,
    },
    
    # DJANGO.DB.BACKENDS: Database query logging (VERY VERBOSE)
    # WARNING: Only enable in development, NEVER in production
    # Uncomment below to see all SQL queries
    # 'django.db.backends': {
    #     'level': 'DEBUG',
    #     'handlers': ['file'],  # File only (console would be overwhelming)
    #     'propagate': False,
    # },
}




LOGGING_CONFIG = {
    'version': 1,                    # Python logging config version (always 1)
    'disable_existing_loggers': False,  # Keep existing loggers (important!)
    'formatters': FORMATTERS,        # Reference our formatters defined above
    'handlers': HANDLERS,            # Reference our handlers defined above
    'loggers': LOGGERS,              # Reference our loggers defined above
    'root': LOGGERS.get('root', {}), # Set root logger config
}




def ensure_log_directory():
    """
    Create logs directory if it doesn't exist.
    Called during Django startup to prevent FileNotFoundError.
    """
    log_dir = os.path.join(BASE_DIR, 'logs')
    os.makedirs(log_dir, exist_ok=True)  # Create if missing, don't fail if exists



