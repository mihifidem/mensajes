from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db.models import F
from .models import Code, Thread, Message
from .serializers import ThreadSerializer, MessageSerializer
from .utils.emailer import send_notification


# --------------------------
# 🔹 VER MENSAJE PÚBLICO (QR/NFC)
# --------------------------
@api_view(['GET'])
def public_view(request, code_value):
    """
    Endpoint público (usado por QR o NFC)
    Permite al destinatario ver el mensaje.
    """
    try:
        code = Code.objects.get(code=code_value)
        thread = Thread.objects.get(code=code)

        # Verificar si expiró
        now = timezone.now()
        expired_by_date = thread.expire_at and thread.expire_at <= now
        expired_by_views = thread.max_views and thread.views_count >= thread.max_views

        if expired_by_date or expired_by_views or thread.state == "expirado":
            thread.state = "expirado"
            thread.save(update_fields=["state"])
            thread.messages.all().delete()
            return Response(
                {"error": "El mensaje ha expirado."},
                status=status.HTTP_410_GONE
            )

        # Incrementar vistas
        Thread.objects.filter(pk=thread.pk).update(views_count=F('views_count') + 1)
        thread.refresh_from_db()

        # Notificar al comprador si está configurado
        if thread.notify_on_view and thread.buyer_email:
            send_notification(
                to_email=thread.buyer_email,
                subject="💌 Tu mensaje fue abierto",
                message=f"El destinatario ha visualizado el mensaje con código {thread.code.code}."
            )

        serializer = ThreadSerializer(thread)
        return Response(serializer.data, status=status.HTTP_200_OK)

    except (Code.DoesNotExist, Thread.DoesNotExist):
        return Response(
            {"error": "Código no válido o no encontrado."},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        print("Error en public_view:", e)
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# --------------------------
# 🔹 RESPUESTA DEL DESTINATARIO
# --------------------------
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def public_reply(request, code_value):
    """
    Permite al destinatario responder (texto/audio/video)
    al mensaje recibido mediante el código QR/NFC.
    """
    try:
        code = Code.objects.get(code=code_value)
        thread = Thread.objects.get(code=code)

        # Verificar que el hilo esté activo
        if thread.state != "activo":
            return Response({"error": "Este mensaje ya expiró."}, status=status.HTTP_410_GONE)

        # Crear mensaje de respuesta
        data = request.data.copy()
        data["thread"] = thread.id
        data["author"] = "recipient"

        serializer = MessageSerializer(data=data)
        if serializer.is_valid():
            message = serializer.save()

            # Incrementar vistas (cada respuesta cuenta como vista)
            thread.views_count = F("views_count") + 1
            thread.save(update_fields=["views_count"])

            # Notificar al comprador si tiene activado notify_on_reply
            if thread.notify_on_reply and thread.buyer_email:
                send_notification(
                    to_email=thread.buyer_email,
                    subject="📩 Has recibido una respuesta",
                    message=f"El destinatario ha respondido al mensaje con código {thread.code.code}."
                )

            return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    except (Code.DoesNotExist, Thread.DoesNotExist):
        return Response({"error": "Código no válido."}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        print("Error en public_reply:", e)
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
