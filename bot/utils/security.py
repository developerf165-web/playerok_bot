import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("ENCRYPTION_KEY")
cipher = Fernet(key.encode())

def encrypt_data(data: str) -> str:
    """Матнро ба рамз табдил медиҳад"""
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(token: str) -> str:
    """Рамзро боз ба матн табдил медиҳад"""
    return cipher.decrypt(token.encode()).decode()