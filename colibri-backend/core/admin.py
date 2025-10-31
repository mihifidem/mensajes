from django.contrib import admin
from .models import Code, Thread, Message


# ========================
#  ADMIN DE CODE
# ========================
@admin.register(Code)
class CodeAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "type",
        "status",
        "ecommerce",
        "order_id",
        "created_at",
    )
    search_fields = ("code", "order_id", "ecommerce")
    list_filter = ("status", "ecommerce", "type")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

    fieldsets = (
        ("Información general", {
            "fields": ("code", "type", "status")
        }),
        ("Integración con tienda", {
            "fields": ("ecommerce", "order_id")
        }),
        ("Timestamps", {
            "fields": ("created_at",)
        }),
    )


# ========================
#  ADMIN DE THREAD
# ========================
@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "code",
        "buyer_email",
        "state",
        "views_count",
        "max_views",
        "expire_at",
        "created_at",
    )
    search_fields = ("buyer_email", "code__code")
    list_filter = ("state",)
    ordering = ("-created_at",)
    readonly_fields = ("views_count", "created_at")

    fieldsets = (
        ("Información general", {
            "fields": ("code", "buyer_email", "state")
        }),
        ("Restricciones", {
            "fields": ("expire_at", "max_views", "views_count")
        }),
        ("Notificaciones", {
            "fields": ("notify_on_view", "notify_on_reply")
        }),
        ("Timestamps", {
            "fields": ("created_at",)
        }),
    )


# ========================
#  ADMIN DE MESSAGE
# ========================
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "thread",
        "author",
        "kind",
        "text_preview",
        "created_at",
    )
    list_filter = ("author", "kind")
    search_fields = ("thread__code__code", "text_body")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

    def text_preview(self, obj):
        """Muestra una vista corta del texto en la lista."""
        if obj.text_body:
            return (obj.text_body[:50] + "...") if len(obj.text_body) > 50 else obj.text_body
        return "—"
    text_preview.short_description = "Contenido"

    fieldsets = (
        ("Mensaje", {
            "fields": ("thread", "author", "kind", "text_body", "media_file", "duration")
        }),
        ("Timestamps", {
            "fields": ("created_at",)
        }),
    )
