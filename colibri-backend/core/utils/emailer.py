from django.core.mail import send_mail
from django.conf import settings


def send_notification(to_email, subject, message):
    """
    Envía un correo electrónico de notificación.
    Retorna True si fue enviado correctamente, False si hubo error.
    """
    if not to_email:
        print("⚠️ No se envió correo: destinatario vacío.")
        return False

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [to_email],
            fail_silently=False,
        )
        print(f"📧 Notificación enviada a {to_email}: {subject}")
        return True
    except Exception as e:
        print(f"❌ Error enviando correo a {to_email}: {e}")
        return False
