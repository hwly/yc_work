from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import base64


def decrypt_data(encrypted_base64: str) -> str:
    key_iv_str = "ZUkrhkbCyJUjRJZD"
    key = key_iv_str.encode('utf-8')
    iv = key_iv_str.encode('utf-8')
    encrypted_data = base64.b64decode(encrypted_base64)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_padded = cipher.decrypt(encrypted_data)
    plaintext = unpad(decrypted_padded, AES.block_size)
    return plaintext.decode('utf-8')


# 示例用法
if __name__ == "__main__":
    # 假设这是从JavaScript端获取的加密数据（Base64格式）
    # 实际使用时替换为真实的加密数据
    example_encrypted = '"id=2033742179036233730"'

    try:
        decrypted_text = decrypt_data(example_encrypted)
        print(f"解密后的内容: {decrypted_text}")
    except Exception as e:
        print(f"解密失败: {str(e)}")