import os
import zlib
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidKey

class FileEncryption:
    VERSION = 1  # Current file format version

    @staticmethod
    def derive_key(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
        """Derive a key from the password using PBKDF2."""
        if salt is None:
            salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = kdf.derive(password.encode('utf-8'))
        return key, salt

    @staticmethod
    def encrypt_file(input_path: str, output_path: str, key: bytes, compress: bool = False):
        """Encrypt a file using AES-GCM and yield progress."""
        try:
            with open(input_path, 'rb') as f_in:
                data = f_in.read()

            compressed = False
            if compress:
                data = zlib.compress(data)
                compressed = True

            nonce = os.urandom(12)
            aesgcm = AESGCM(key)
            ciphertext = aesgcm.encrypt(nonce, data, None)

            # Format: [version][compressed_flag][nonce][ciphertext]
            with open(output_path, 'wb') as f_out:
                f_out.write(bytes([FileEncryption.VERSION]))           # Version byte
                f_out.write(bytes([1 if compressed else 0]))           # Compressed flag
                f_out.write(nonce)                                     # Nonce (12 bytes)
                f_out.write(ciphertext)                                # Ciphertext

            total_size = len(data)
            for i in range(0, 101, 10):
                yield i

        except Exception as e:
            raise ValueError(f"Encryption failed: {str(e)}")

    @staticmethod
    def decrypt_file(input_path: str, output_path: str, key: bytes, decompress: bool = False):
        """Decrypt a file using AES-GCM and yield progress."""
        try:
            with open(input_path, 'rb') as f_in:
                file_data = f_in.read()

            # Read version
            version = file_data[0]
            offset = 1

            if version == 1:
                # Current format: [version][compressed_flag][nonce][ciphertext]
                compressed_flag = file_data[offset]
                offset += 1
                file_compressed = (compressed_flag == 1)
                nonce = file_data[offset:offset + 12]
                offset += 12
                ciphertext = file_data[offset:]
            else:
                # Legacy format (old files): [nonce][ciphertext]
                nonce = file_data[:12]
                ciphertext = file_data[12:]
                file_compressed = decompress  # Assume based on user setting

            if len(nonce) != 12:
                raise ValueError("Invalid encrypted file format: nonce missing or corrupted")

            aesgcm = AESGCM(key)
            try:
                plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            except InvalidKey:
                raise ValueError("Decryption failed: Incorrect password or corrupted file")

            # Decompress if the file was compressed
            if file_compressed:
                if not decompress:
                    raise ValueError("File is compressed but decompression is not enabled")
                try:
                    plaintext = zlib.decompress(plaintext)
                except zlib.error as e:
                    raise ValueError(f"Decompression failed: {str(e)}")

            with open(output_path, 'wb') as f_out:
                f_out.write(plaintext)

            for i in range(0, 101, 10):
                yield i

        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")

    @staticmethod
    def encrypt_text(text: str, password: str) -> str:
        """Encrypt text using AES-GCM and return as base64 string."""
        key, salt = FileEncryption.derive_key(password)
        data = text.encode('utf-8')
        nonce = os.urandom(12)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, data, None)
        combined = salt + nonce + ciphertext
        return base64.b64encode(combined).decode('utf-8')

    @staticmethod
    def decrypt_text(encoded_text: str, password: str) -> str:
        """Decrypt base64-encoded text using AES-GCM."""
        combined = base64.b64decode(encoded_text.encode('utf-8'))
        if len(combined) < 28:
            raise ValueError("Invalid encrypted text format")
        salt = combined[:16]
        nonce = combined[16:28]
        ciphertext = combined[28:]
        key, _ = FileEncryption.derive_key(password, salt)
        aesgcm = AESGCM(key)
        try:
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext.decode('utf-8')
        except InvalidKey:
            raise ValueError("Decryption failed: Incorrect password or corrupted data")