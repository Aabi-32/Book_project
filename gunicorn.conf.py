bind = "0.0.0.0:8000"
workers = 3
timeout = 60

# Send all logs to stdout/stderr so Docker captures them
accesslog = "-"
errorlog = "-"
loglevel = "debug"
