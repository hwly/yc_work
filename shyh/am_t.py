from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64

# 固定密钥和IV
KEY_STR = "Yi6p!x2VeD8DqRDb9!^Vnv48H1o#C6SE"
IV_STR = "zvOTGkonQ44X2V$&"


# 处理密钥和IV
def prepare_key_iv(key_str, iv_str):
    """准备符合要求的密钥和IV"""
    key = key_str.encode('utf-8')
    iv = iv_str.encode('utf-8')

    # 确保密钥长度为32字节(AES-256)
    if len(key) < 32:
        key = key.ljust(32, b'\0')
    else:
        key = key[:32]

    # 确保IV长度为16字节
    if len(iv) < 16:
        iv = iv.ljust(16, b'\0')
    else:
        iv = iv[:16]

    return key, iv


# 准备密钥和IV
KEY, IV = prepare_key_iv(KEY_STR, IV_STR)


def encrypt_text(plaintext):
    """加密文本"""
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    padded_data = pad(plaintext.encode('utf-8'), AES.block_size)
    ciphertext = cipher.encrypt(padded_data)
    ciphertext_en = ciphertext.hex()
    # ciphertext_en = base64.b64encode(ciphertext).decode('utf-8')
    return ciphertext_en


def decrypt_text(ciphertext_b64):
    """解密文本"""
    ciphertext = base64.b64decode(ciphertext_b64)
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    decrypted_data = cipher.decrypt(ciphertext)
    plaintext = unpad(decrypted_data, AES.block_size)
    return plaintext.decode('utf-8')


# 使用示例
def simple_example():
    print("=== 简单使用示例 ===")

    plaintext = '{"lx":"GetZbkzjbaxxList","uid":"","xzbm":"","currentpage":1,"pagesize":15,"tj":"","fnumber":""}'
    print(f"原文: {plaintext}")

    # 加密
    encrypted = encrypt_text(plaintext)
    print(f"密文: {encrypted}")

    # 解密
    decrypted = decrypt_text(encrypted)
    print(f"解密: {decrypted}")

    print(f"成功: {plaintext == decrypted}")


# 运行简单示例
simple_example()