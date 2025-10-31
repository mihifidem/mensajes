from django.urls import path
from . import views
from . import views_public  # 👈 nuevo archivo

urlpatterns = [
    # Webhook WooCommerce
    path('webhooks/order/', views.receive_order, name='receive_order'),

    # Hilos
    path('threads/', views.create_thread, name='create_thread'),
    path('threads/<str:code_value>/', views.get_thread, name='get_thread'),

    # Mensajes
    path('messages/', views.create_message, name='create_message'),

    # PÚBLICO (QR / NFC)
    path('public/<str:code_value>/', views_public.public_view, name='public_view'),
    path('public/<str:code_value>/reply/', views_public.public_reply, name='public_reply'),
]
