"""
Модуль для шифрования/дешифрования данных
"""
import base64
from cryptography.fernet import Fernet
import os


# Получаем ключ шифрования из переменных окружения
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")

if not ENCRYPTION_KEY:
    # Если ключа нет - генерируем новый (только для разработки!)
    ENCRYPTION_KEY = Fernet.generate_key().decode()
    print(f"⚠️ ВНИМАНИЕ! Сгенерирован новый ключ: {ENCRYPTION_KEY}")
    print("Добавьте его в .env файл: ENCRYPTION_KEY={ENCRYPTION_KEY}")

cipher_suite = Fernet(ENCRYPTION_KEY.encode() if isinstance(ENCRYPTION_KEY, str) else ENCRYPTION_KEY)


def encrypt_data(data: str) -> str:
    """
    Шифрование данных
    
    Args:
        data: Строка для шифрования
        
    Returns:
        Зашифрованная строка в Base64
    """
    try:
        encrypted = cipher_suite.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()
    except Exception as e:
        print(f"❌ Ошибка шифрования: {e}")
        raise


def decrypt_data(encrypted_data: str) -> str:
    """
    Дешифрование данных
    
    Args:
        encrypted_data: Зашифрованная строка в Base64
        
    Returns:
        Расшифрованная строка
    """
    try:
        decoded = base64.b64decode(encrypted_data.encode())
        decrypted = cipher_suite.decrypt(decoded)
        return decrypted.decode()
    except Exception as e:
        print(f"❌ Ошибка дешифрования: {e}")
        raise