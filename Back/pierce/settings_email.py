
# Email Configuration (Console Backend for Development)
# 실제 이메일 전송을 위해서는 SMTP 설정이 필요합니다 (Gmail 등)
# 현재는 개발용으로 터미널(Console)에 이메일 내용이 출력됩니다.
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# [Production SMTP Example]
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'your-email@gmail.com'
# EMAIL_HOST_PASSWORD = 'your-app-password'  # Google App Password
