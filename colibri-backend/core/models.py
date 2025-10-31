from django.db import models
from django.utils import timezone


# ---------------------------------
# 🟢 MODELO CODE
# ---------------------------------
class Code(models.Model):
    CODE_TYPE = [
        ('QR', 'Código QR'),
        ('NFC', 'Etiqueta NFC'),
    ]
    STATUS = [
        ('libre', 'Libre'),
        ('asignado', 'Asignado'),
        ('consumido', 'Consumido'),
        ('expirado', 'Expirado'),
    ]

    code = models.CharField(max_length=20, unique=True)
    type = models.CharField(max_length=5, choices=CODE_TYPE, default='QR')
    status = models.CharField(max_length=10, choices=STATUS, default='libre')
    ecommerce = models.CharField(max_length=50, blank=True, null=True)
    order_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} ({self.status})"


# ---------------------------------
# 🔵 MODELO THREAD
# ---------------------------------
class Thread(models.Model):
    STATE = [
        ('activo', 'Activo'),
        ('expirado', 'Expirado'),
        ('borrado', 'Borrado'),
    ]

    code = models.OneToOneField(Code, on_delete=models.CASCADE, related_name='thread')
    buyer_email = models.EmailField(blank=True, null=True)
    recipient_hint = models.CharField(max_length=100, blank=True, null=True)
    expire_at = models.DateTimeField(blank=True, null=True)
    max_views = models.IntegerField(blank=True, null=True)
    views_count = models.IntegerField(default=0)
    notify_on_view = models.BooleanField(default=True)
    notify_on_reply = models.BooleanField(default=True)
    state = models.CharField(max_length=10, choices=STATE, default='activo')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Hilo {self.id} - {self.code.code}"

    def is_expired(self):
        """
        Devuelve True si el hilo está expirado por fecha o número de visualizaciones.
        """
        now = timezone.now()
        if self.expire_at and self.expire_at <= now:
            return True
        if self.max_views and self.views_count >= self.max_views:
            return True
        return False


# ---------------------------------
# 🟣 MODELO MESSAGE
# ---------------------------------
class Message(models.Model):
    AUTHOR = [
        ('buyer', 'Comprador'),
        ('recipient', 'Destinatario'),
    ]
    KIND = [
        ('text', 'Texto'),
        ('audio', 'Audio'),
        ('video', 'Video'),
    ]

    # ✅ referencia por string evita errores de orden de carga
    thread = models.ForeignKey('Thread', on_delete=models.CASCADE, related_name='messages')
    author = models.CharField(max_length=10, choices=AUTHOR)
    kind = models.CharField(max_length=10, choices=KIND)
    text_body = models.TextField(blank=True, null=True)
    media_file = models.FileField(upload_to='messages/', blank=True, null=True)
    duration = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mensaje {self.id} ({self.kind}) de {self.author}"
