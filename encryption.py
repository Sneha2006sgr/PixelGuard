"""
AES-256 Encryption and Decryption Module
Handles secure encryption/decryption of data using AES-256-GCM
"""

import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC as PBKDF2


class EncryptionHandler:
    """Handles AES-256 encryption and decryption operations"""

    SALT_SIZE = 16
    NONCE_SIZE = 12
    KEY_SIZE = 32  # 256 bits
    ITERATIONS = 100000

    @staticmethod
    def derive_key(passphrase: str, salt: bytes) -> bytes:
        """
        Derive a cryptographic key from passphrase using PBKDF2

        Args:
            passphrase: User-provided passphrase
            salt: Random salt for key derivation

        Returns:
            32-byte derived key
        """
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=EncryptionHandler.KEY_SIZE,
            salt=salt,
            iterations=EncryptionHandler.ITERATIONS,
        )
        return kdf.derive(passphrase.encode('utf-8'))

    @staticmethod
    def encrypt(data: bytes, passphrase: str) -> bytes:
        """
        Encrypt data using AES-256-GCM

        Args:
            data: Plain data to encrypt
            passphrase: User-provided passphrase

        Returns:
            Encrypted data with salt and nonce prepended
            Format: [salt(16)][nonce(12)][ciphertext]
        """
        # Generate random salt and nonce
        salt = os.urandom(EncryptionHandler.SALT_SIZE)
        nonce = os.urandom(EncryptionHandler.NONCE_SIZE)

        # Derive key from passphrase
        key = EncryptionHandler.derive_key(passphrase, salt)

        # Encrypt data
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, data, None)

        # Return: salt + nonce + ciphertext
        return salt + nonce + ciphertext

    @staticmethod
    def decrypt(encrypted_data: bytes, passphrase: str) -> bytes:
        """
        Decrypt data using AES-256-GCM

        Args:
            encrypted_data: Data with salt, nonce, and ciphertext
            passphrase: User-provided passphrase

        Returns:
            Decrypted plaintext data

        Raises:
            ValueError: If decryption fails (wrong passphrase or corrupted data)
        """
        # Extract salt, nonce, and ciphertext
        salt = encrypted_data[:EncryptionHandler.SALT_SIZE]
        nonce = encrypted_data[EncryptionHandler.SALT_SIZE:EncryptionHandler.SALT_SIZE + EncryptionHandler.NONCE_SIZE]
        ciphertext = encrypted_data[EncryptionHandler.SALT_SIZE + EncryptionHandler.NONCE_SIZE:]

        # Derive key from passphrase
        key = EncryptionHandler.derive_key(passphrase, salt)

        # Decrypt data
        aesgcm = AESGCM(key)
        try:
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext
        except Exception as e:
            raise ValueError("Decryption failed. Invalid passphrase or corrupted data.") from e
