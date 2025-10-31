from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db.models import F, Q
from .models import Code, Thread, Message
from .serializers import CodeSerializer, ThreadSerializer, MessageSerializer
from .utils.emailer import send_notification
import secrets


# --------------------------
# 🔹 FUNCIONES AUXILIARES
# --------------------------

def generate_code():
    """Genera un código único tipo NFCQ-XXXXXX"""
    return "NFCQ-" + secrets.token_hex(3).upper()


# --------------------------
# 🔹 WEBHOOK DESDE WOOCOMMERCE
# --------------------------
@api_view(['POST'])
def receive_order(request):
    """
    Recibe un pedido desde WooCommerce y asigna un código libre o crea uno nuevo.
    """
    try:
        order_id = request.data.get('id')
        buyer_email = request.data.get('billing', {}).get('email')
        ecommerce = "WooCommerce"

        # Buscar un código libre
        code = Code.objects.filter(status='libre').first()
        if not code:
            code = Code.objects.create(
                code=generate_code(),
                status='asignado',
                ecommerce=ecommerce,
                order_id=order_id
            )
        else:
            code.status = 'asignado'
            code.ecommerce = ecommerce
            code.order_id = order_id
            code.save()

        return Response({
            'success': True,
            'assigned_code': code.code,
            'link': f'https://tusitioapp.com/c/{code.code}'
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Error en webhook:", e)
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# --------------------------
# 🔹 CREAR HILO (THREAD)
# --------------------------
@api_view(['POST'])
def create_thread(request):
    """
    Crea un hilo (thread) asociado a un código cuando el comprador graba un mensaje.
    """
    code_value = request.data.get('code')
    buyer_email = request.data.get('buyer_email')

    code = Code.objects.filter(code=code_value, status='asignado').first()
    if not code:
        return Response({'error': 'Código no válido o no asignado'}, status=status.HTTP_400_BAD_REQUEST)

    # Crear hilo
    thread = Thread.objects.create(
        code=code,
        buyer_email=buyer_email,
        expire_at=request.data.get('expire_at'),
        max_views=request.data.get('max_views'),
        notify_on_view=request.data.get('notify_on_view', True),
        notify_on_reply=request.data.get('notify_on_reply', True),
    )

    return Response(ThreadSerializer(thread).data, status=status.HTTP_201_CREATED)


# --------------------------
# 🔹 CREAR MENSAJE
# --------------------------
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def create_message(request):
    """
    Crea un mensaje (texto, audio o vídeo). 
    Soporta multipart/form-data para archivos.
    """
    serializer = MessageSerializer(data=request.data)
    if serializer.is_valid():
        message = serializer.save()
        thread = message.thread

        # Si el autor es el destinatario → incrementar vistas
        if message.author == 'recipient':
            thread.views_count = F('views_count') + 1
            thread.save(update_fields=['views_count'])

            # Notificar al comprador si así lo configuró
            if thread.notify_on_view and thread.buyer_email:
                send_notification(
                    to_email=thread.buyer_email,
                    subject="💌 Tu mensaje ha sido visto",
                    message=f"El destinatario ha visualizado el mensaje asociado al código {thread.code.code}."
                )

        # Si el autor es el destinatario y responde
        if message.author == 'recipient' and thread.notify_on_reply and thread.buyer_email:
            send_notification(
                to_email=thread.buyer_email,
                subject="📩 Has recibido una respuesta",
                message=f"El destinatario ha respondido a tu mensaje ({thread.code.code})."
            )

        # Verificar expiración (por vistas o fecha)
        check_and_expire_thread(thread)

        return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --------------------------
# 🔹 OBTENER HILO COMPLETO
# --------------------------
@api_view(['GET'])
def get_thread(request, code_value):
    """
    Devuelve un hilo completo (Thread + Messages) por su código.
    """
    try:
        code = Code.objects.get(code=code_value)
        thread = Thread.objects.get(code=code)

        # Si ya expiró → avisar
        if thread.state == 'expirado':
            return Response({'error': 'Este hilo ha expirado.'}, status=status.HTTP_410_GONE)

        serializer = ThreadSerializer(thread)
        return Response(serializer.data, status=status.HTTP_200_OK)

    except (Code.DoesNotExist, Thread.DoesNotExist):
        return Response({'error': 'Código o hilo no encontrado'}, status=status.HTTP_404_NOT_FOUND)


# --------------------------
# 🔹 FUNCIÓN INTERNA DE EXPIRACIÓN
# --------------------------
def check_and_expire_thread(thread):
    """
    Verifica si un hilo ha llegado a su fecha límite o al máximo de visualizaciones.
    Si es así, lo marca como expirado y borra sus mensajes.
    """
    now = timezone.now()

    expired_by_date = thread.expire_at and thread.expire_at <= now
    expired_by_views = thread.max_views and thread.views_count >= thread.max_views

    if expired_by_date or expired_by_views:
        thread.state = 'expirado'
        thread.save(update_fields=['state'])
        thread.messages.all().delete()
        print(f"Hilo {thread.id} expirado automáticamente.")
