from django.urls import path
from .views import encrypt_file, decrypt_file, history, download_encrypted_file, decrypt_from_history, download_decrypted_file

urlpatterns = [
    path("encrypt/", encrypt_file, name="encrypt"),
    path("decrypt/", decrypt_file, name="decrypt"),
    path('history/', history, name='history'),
    path('download/<int:file_id>/', download_encrypted_file, name='download_encrypted_file'),
    path('download_decrypted/<int:file_id>/', download_decrypted_file, name='download_decrypted_file'),
    path('decrypt_from_history/<int:file_id>/', decrypt_from_history, name='decrypt_from_history'),
]
