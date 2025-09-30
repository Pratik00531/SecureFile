import os
import subprocess
import sys
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import models
from django.core.files.storage import FileSystemStorage
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.core.files import File
from .aes_crypto import aes_encrypt, aes_decrypt
from .rsa_crypto import generate_rsa_keys, rsa_encrypt_file, rsa_decrypt_file
from .blowfish_crypto import blowfish_encrypt, blowfish_decrypt
from .hybrid_crypto import hybrid_encrypt, hybrid_decrypt
from .models import DeletedFile, EncryptionHistory


# Get the project base directory dynamically
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS_DIR = os.path.join(BASE_DIR, "keys")  # Ensure keys are stored in the project folder
PUBLIC_KEY_PATH = os.path.join(KEYS_DIR, "public_key.pem")
PRIVATE_KEY_PATH = os.path.join(KEYS_DIR, "private_key.pem")
ATTEMPT_LIMIT = 5  # Maximum allowed password attempts

# Ensure the `keys` directory exists
os.makedirs(KEYS_DIR, exist_ok=True)


# Dictionary to track failed attempts
failed_attempts = {}

def ensure_rsa_keys():
    if not os.path.exists(PRIVATE_KEY_PATH) or not os.path.exists(PUBLIC_KEY_PATH):
        generate_rsa_keys(KEYS_DIR)

def encrypt_file(request):
    try:
        if request.method == "POST":
            # Get uploaded file from form
            uploaded_file = request.FILES.get('file')
            
            if not uploaded_file:
                messages.error(request, "No file selected or file upload failed.")
                return redirect("encrypt")

            # Save uploaded file temporarily
            fs = FileSystemStorage()
            filename = fs.save(uploaded_file.name, uploaded_file)
            file_path = fs.path(filename)

            algorithm = request.POST.get("algorithm")
            password = request.POST.get("password", None)
            hybrid_choice = request.POST.get("hybrid_choice", None)

            # Perform encryption
            encrypted_file_path = None
            if algorithm == "AES":
                encrypted_file_path = aes_encrypt(file_path, password)
            elif algorithm == "RSA":
                ensure_rsa_keys()
                encrypted_file_path = rsa_encrypt_file(file_path, PUBLIC_KEY_PATH)
            elif algorithm == "Blowfish":
                encrypted_file_path = blowfish_encrypt(file_path, password)
            elif algorithm == "Hybrid":
                ensure_rsa_keys()
                encrypted_file_path = hybrid_encrypt(file_path, hybrid_choice, password)

            # Save encrypted file to model for download
            if encrypted_file_path and os.path.exists(encrypted_file_path):
                with open(encrypted_file_path, 'rb') as encrypted_file:
                    django_file = File(encrypted_file)
                    
                    # Create encryption history record with the encrypted file
                    history_record = EncryptionHistory.objects.create(
                        user=request.user,
                        filename=os.path.basename(file_path),
                        file_location=file_path,
                        encryption_method=algorithm if algorithm != "Hybrid" else f"Hybrid ({hybrid_choice})",
                        action_type='ENCRYPT'
                    )
                    
                    # Save the encrypted file
                    encrypted_filename = f"{os.path.splitext(uploaded_file.name)[0]}_encrypted{os.path.splitext(encrypted_file_path)[1]}"
                    history_record.encrypted_file.save(encrypted_filename, django_file, save=True)

                # Return JSON response with download URL for automatic download
                return JsonResponse({
                    'status': 'success',
                    'message': f"File '{uploaded_file.name}' encrypted successfully!",
                    'download_url': f'/file_crypto/download/{history_record.id}/',
                    'redirect_url': '/file_crypto/encrypt/'
                })
            else:
                messages.error(request, "Encryption failed. Please try again.")

        return render(request, "encrypt.html")
    except Exception as e:
        messages.error(request, f"An error occurred during encryption: {e}")
        return redirect("encrypt")

def decrypt_file(request):
    try:
        if request.method == "POST":
            # Get uploaded file from form
            uploaded_file = request.FILES.get('file')
            
            if not uploaded_file:
                messages.error(request, "No file selected or file upload failed.")
                return redirect("decrypt")

            # Save uploaded file temporarily
            fs = FileSystemStorage()
            filename = fs.save(uploaded_file.name, uploaded_file)
            file_path = fs.path(filename)

            algorithm = request.POST.get("algorithm")
            password = request.POST.get("password", None)
            hybrid_choice = request.POST.get("hybrid_choice", None)

            if algorithm in ["RSA", "Hybrid"]:
                ensure_rsa_keys()

            if algorithm in ["RSA", "Hybrid"] and "RSA" in hybrid_choice:
                if not os.path.exists(PRIVATE_KEY_PATH):
                    messages.error(request, f"Private key not found! Expected at: {PRIVATE_KEY_PATH}")
                    return render(request, "decrypt.html")

            if file_path not in failed_attempts:
                failed_attempts[file_path] = 0

            success = False
            decrypted_file_path = None
            
            if algorithm == "AES":
                decrypted_file_path = aes_decrypt(file_path, password)
                success = decrypted_file_path is not None
            elif algorithm == "RSA":
                decrypted_file_path = rsa_decrypt_file(file_path, PRIVATE_KEY_PATH)
                success = decrypted_file_path is not None
            elif algorithm == "Blowfish":
                decrypted_file_path = blowfish_decrypt(file_path, password)
                success = decrypted_file_path is not None
            elif algorithm == "Hybrid":
                decrypted_file_path = hybrid_decrypt(file_path, hybrid_choice, password)
                success = decrypted_file_path is not None

            if success and decrypted_file_path and os.path.exists(decrypted_file_path):
                failed_attempts[file_path] = 0
                
                # Save decrypted file to model
                with open(decrypted_file_path, 'rb') as decrypted_file:
                    django_file = File(decrypted_file)
                    
                    # Create decryption history record with the decrypted file
                    history_record = EncryptionHistory.objects.create(
                        user=request.user,
                        filename=os.path.basename(decrypted_file_path),
                        file_location=decrypted_file_path,
                        encryption_method=algorithm if algorithm != "Hybrid" else f"Hybrid ({hybrid_choice})",
                        action_type='DECRYPT'
                    )
                    
                    # Save the decrypted file
                    decrypted_filename = f"{os.path.splitext(uploaded_file.name)[0]}_decrypted{os.path.splitext(decrypted_file_path)[1]}"
                    history_record.decrypted_file.save(decrypted_filename, django_file, save=True)

                # Return JSON response with download URL for automatic download
                return JsonResponse({
                    'status': 'success',
                    'message': f"File '{uploaded_file.name}' decrypted successfully!",
                    'download_url': f'/file_crypto/download_decrypted/{history_record.id}/',
                    'redirect_url': '/file_crypto/decrypt/'
                })
            else:
                failed_attempts[file_path] += 1
                remaining_attempts = ATTEMPT_LIMIT - failed_attempts[file_path]

                if remaining_attempts > 0:
                    return JsonResponse({
                        'status': 'error',
                        'message': f"Incorrect password. {remaining_attempts} attempts left."
                    })
                else:
                    # Store file in database before deleting
                    with open(file_path, "rb") as f:
                        fs_delete = FileSystemStorage()
                        saved_file = fs_delete.save(f"deleted_files/{os.path.basename(file_path)}", f)
                        DeletedFile.objects.create(filename=os.path.basename(file_path), file=saved_file)
                    
                    os.remove(file_path)  # Delete file permanently
                    del failed_attempts[file_path]
                    return JsonResponse({
                        'status': 'error',
                        'message': "Too many failed attempts! File deleted permanently."
                    })

        return render(request, "decrypt.html")

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f"An unexpected error occurred: {str(e)}"
        })

@login_required
def download_decrypted_file(request, file_id):
    try:
        history_record = EncryptionHistory.objects.get(id=file_id, user=request.user, action_type='DECRYPT')
        if history_record.decrypted_file:
            response = HttpResponse(history_record.decrypted_file.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{history_record.filename}"'
            return response
        else:
            messages.error(request, "Decrypted file not found or access denied.")
            return redirect("decrypt")
    except EncryptionHistory.DoesNotExist:
        messages.error(request, "Decrypted file not found or access denied.")
        return redirect("decrypt")

@login_required
def download_encrypted_file(request, file_id):
    try:
        history_record = EncryptionHistory.objects.get(id=file_id, user=request.user)
        if history_record.encrypted_file:
            response = HttpResponse(history_record.encrypted_file.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{history_record.filename}_encrypted"'
            return response
        else:
            messages.error(request, "File not found or access denied.")
            return redirect("encrypt")
    except EncryptionHistory.DoesNotExist:
        messages.error(request, "File not found or access denied.")
        return redirect("encrypt")

@login_required
def history(request):
    encrypt_history = EncryptionHistory.objects.filter(user=request.user, action_type='ENCRYPT').order_by('-timestamp')
    decrypt_history = EncryptionHistory.objects.filter(user=request.user, action_type='DECRYPT').order_by('-timestamp')
    return render(request, "history.html", {
        "encrypt_history": encrypt_history,
        "decrypt_history": decrypt_history
    })

@login_required
def decrypt_from_history(request, file_id):
    """Decrypt a file directly from history"""
    try:
        if request.method == "POST":
            history_record = EncryptionHistory.objects.get(id=file_id, user=request.user, action_type='ENCRYPT')
            
            if not history_record.encrypted_file:
                return JsonResponse({'status': 'error', 'message': 'Encrypted file not found.'})
            
            password = request.POST.get("password", None)
            algorithm = history_record.encryption_method
            
            # Save encrypted file temporarily for decryption
            temp_encrypted_path = f"/tmp/{history_record.filename}_encrypted"
            with open(temp_encrypted_path, 'wb') as temp_file:
                history_record.encrypted_file.seek(0)
                temp_file.write(history_record.encrypted_file.read())
            
            success = False
            decrypted_file_path = None
            
            if "AES" in algorithm:
                decrypted_file_path = aes_decrypt(temp_encrypted_path, password)
                success = decrypted_file_path is not None
            elif "RSA" in algorithm:
                ensure_rsa_keys()
                decrypted_file_path = rsa_decrypt_file(temp_encrypted_path, PRIVATE_KEY_PATH)
                success = decrypted_file_path is not None
            elif "Blowfish" in algorithm:
                decrypted_file_path = blowfish_decrypt(temp_encrypted_path, password)
                success = decrypted_file_path is not None
            elif "Hybrid" in algorithm:
                ensure_rsa_keys()
                # Extract hybrid choice from algorithm string
                hybrid_choice = algorithm.split("(")[1].split(")")[0] if "(" in algorithm else "1"
                decrypted_file_path = hybrid_decrypt(temp_encrypted_path, hybrid_choice, password)
                success = decrypted_file_path is not None
            
            if success and decrypted_file_path and os.path.exists(decrypted_file_path):
                # Save decrypted file to model
                with open(decrypted_file_path, 'rb') as decrypted_file:
                    django_file = File(decrypted_file)
                    
                    # Create decryption history record with the decrypted file
                    decrypt_record = EncryptionHistory.objects.create(
                        user=request.user,
                        filename=history_record.filename,
                        file_location=decrypted_file_path,
                        encryption_method=algorithm,
                        action_type='DECRYPT'
                    )
                    
                    # Save the decrypted file
                    decrypted_filename = f"{os.path.splitext(history_record.filename)[0]}_decrypted{os.path.splitext(decrypted_file_path)[1]}"
                    decrypt_record.decrypted_file.save(decrypted_filename, django_file, save=True)

                return JsonResponse({
                    'status': 'success', 
                    'message': f'File "{history_record.filename}" decrypted successfully!',
                    'download_url': f'/file_crypto/download_decrypted/{decrypt_record.id}/'
                })
            else:
                return JsonResponse({'status': 'error', 'message': 'Incorrect password or decryption failed.'})
                
        return JsonResponse({'status': 'error', 'message': 'Invalid request method.'})
    except EncryptionHistory.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'File not found or access denied.'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'An error occurred: {str(e)}'})

@login_required
def history(request):
    encrypt_history = EncryptionHistory.objects.filter(user=request.user, action_type='ENCRYPT').order_by('-timestamp')
    decrypt_history = EncryptionHistory.objects.filter(user=request.user, action_type='DECRYPT').order_by('-timestamp')
    return render(request, "history.html", {
        "encrypt_history": encrypt_history,
        "decrypt_history": decrypt_history
    })