from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import base64


def aes_ecb_decrypt(ciphertext, key):
    """
    AES-ECB 模式解密 (PKCS7 填充)

    :param ciphertext: 密文（Base64 字符串或字节）
    :param key: 密钥（16/24/32 字节）
    :return: 解密后的明文（字符串）
    """
    # 处理 Base64 编码的输入
    if isinstance(ciphertext, str):
        ciphertext = base64.b64decode(ciphertext)

    # 创建 AES-ECB 解密器
    cipher = AES.new(key, AES.MODE_ECB)

    # 执行解密
    decrypted_data = cipher.decrypt(ciphertext)

    # 移除 PKCS7 填充
    plaintext = unpad(decrypted_data, AES.block_size)

    return plaintext.decode('utf-8')


'0a03611b60cb499496e46f2055e50eb3---[{"x":52,"y":50},{"x":154,"y":48},{"x":213,"y":19}]'


# 示例使用
if __name__ == "__main__":
    # 密钥（16字节 = AES-128）
    key = b'9bdd1b4439457352'

    # 示例密文（Base64 格式）
    encrypted_data = "b'2jmj7l5rSw0yVb/vlWAYkK/YBwk='"

    # 更真实的示例密文（对应明文 "Hello, AES with PKCS7!"）
    real_encrypted = "dBtHH5LJrWfGBnfw+yzd+tO/HQorpQkvBs2rEuzaT9io2KS7WFxH5n4Dz8djPDletVPW4zezHiC0/LK/Nbcew+lLMKnI8Zd/ecwCTuchxWh1886BhAKKHZ0Tt1RuRKb+B4QYKf0ol/EgaBuke/eI0g=="


    try:
        # 解密
        decrypted_text = aes_ecb_decrypt(real_encrypted, key)
        print("解密成功！")
        print("解密结果:", decrypted_text)
    except Exception as e:
        print("解密失败:", str(e))
    finally:
        print("\n注意：ECB 模式不推荐用于生产环境，请考虑更安全的模式如 GCM 或 CBC")