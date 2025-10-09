from django.conf import settings
from django.core.mail import send_mail


def send_verification_email(email, code):
    subject = "Email Verification Code"
    message = f"Your verification code is: {code}"
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST,
        [email],
        fail_silently=False,
    )
