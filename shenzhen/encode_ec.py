from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
import base64


def crypto_encrypt(data, key="OwHFCr6b2KOrldtm"):
    # 转换为字节
    key_bytes = key.encode('utf-8')
    data_bytes = data.encode('utf-8')

    # PKCS7 填充
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(data_bytes) + padder.finalize()

    # AES-ECB 加密
    cipher = Cipher(algorithms.AES(key_bytes), modes.ECB(), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_data) + encryptor.finalize()

    # Base64 编码
    return base64.b64encode(ciphertext).decode('utf-8')

print(crypto_encrypt('{"x":156,"y":5}'))