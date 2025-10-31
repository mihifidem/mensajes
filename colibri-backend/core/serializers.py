from rest_framework import serializers
from .models import Code, Thread, Message


# --------------------------
# 🔹 SERIALIZER DE CÓDIGOS
# --------------------------
class CodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Code
        fields = '__all__'


# --------------------------
# 🔹 SERIALIZER DE MENSAJES
# --------------------------
class MessageSerializer(serializers.ModelSerializer):
    """
    Serializer para subir texto o archivos (audio, video).
    Acepta multipart/form-data.
    """
    class Meta:
        model = Message
        fields = '__all__'

    def validate(self, data):
        """
        Validación personalizada:
        - Si el tipo es 'text', debe tener texto.
        - Si es 'audio' o 'video', debe incluir media_file.
        """
        kind = data.get('kind')
        text_body = data.get('text_body')
        media_file = data.get('media_file')

        if kind == 'text' and not text_body:
            raise serializers.ValidationError("Debe incluir texto si el tipo es 'text'.")
        if kind in ['audio', 'video'] and not media_file:
            raise serializers.ValidationError("Debe adjuntar un archivo si el tipo es audio o video.")

        return data


# --------------------------
# 🔹 SERIALIZER DE HILOS
# --------------------------
class ThreadSerializer(serializers.ModelSerializer):
    """
    Incluye todos los mensajes y los datos del código.
    """
    messages = MessageSerializer(many=True, read_only=True)
    code = CodeSerializer(read_only=True)

    class Meta:
        model = Thread
        fields = '__all__'
