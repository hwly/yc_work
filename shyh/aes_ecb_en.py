from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import base64
import os


def aes_ecb_encrypt(plaintext: bytes, key: bytes) -> bytes:
    """
    AES-ECB加密
    :param plaintext: 明文字节数据
    :param key: 密钥字节数据(16/24/32字节对应AES-128/192/256)
    :return: Base64编码的加密结果
    """
    # 验证密钥长度
    if len(key) not in [16, 24, 32]:
        raise ValueError("密钥长度必须为16/24/32字节")

    # 创建AES-ECB加密器
    cipher = AES.new(key, AES.MODE_ECB)

    # 填充并加密数据
    padded_data = pad(plaintext, AES.block_size)
    ciphertext = cipher.encrypt(padded_data)

    return base64.b64encode(ciphertext)


# 示例使用（同上）
if __name__ == "__main__":
    secret_key = b'GfbOHVczZJooLFGo'
    plaintext_data = b'{"x":53.8625,"y":5}'


    encrypted = aes_ecb_encrypt(plaintext_data, secret_key)
    print("加密结果 (Base64):", encrypted.decode())