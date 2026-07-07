"""
Gunicorn configuration file for CEMEX Procurement System
Production-ready settings for IBM Code Engine deployment
"""

import multiprocessing
import os

# Server socket
bind = f"0.0.0.0:{os.getenv('PORT', '8080')}"
backlog = 2048

# Worker processes
# Keep this LOW: each worker holds its own SQLAlchemy pool, and Db2 Lite caps
# total connections at 15. Budget = workers * (pool_size + max_overflow).
# Default 2 workers * (2 + 2) = 8 connections. The cpu*2+1 rule does not apply
# when the bottleneck is a connection-limited database. Override via env.
workers = int(os.getenv('GUNICORN_WORKERS', '2'))
worker_class = 'sync'
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50
timeout = 120
keepalive = 5

# Logging
accesslog = '-'
errorlog = '-'
loglevel = os.getenv('LOG_LEVEL', 'info')
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = 'cemex-procurement'

# Server mechanics
daemon = False
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (if needed in future)
keyfile = None
certfile = None

# Built by Sabo with the help of Bob 
