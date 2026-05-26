import json

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

KEY_STR = "Yi6p!x2VeD8DqRDb9!^Vnv48H1o#C6SE"
IV_STR = "zvOTGkonQ44X2V$&"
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
KEY, IV = prepare_key_iv(KEY_STR, IV_STR)
def encrypt_text(plaintext):
    """加密文本"""
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    padded_data = pad(plaintext.encode('utf-8'), AES.block_size)
    ciphertext = cipher.encrypt(padded_data)
    ciphertext_en = ciphertext.hex()
    # ciphertext_en = base64.b64encode(ciphertext).decode('utf-8')
    return ciphertext_en


headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Origin": "http://dzzw.scjs.net.cn:8013",
    "Pragma": "no-cache",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest"
}

url = "http://dzzw.scjs.net.cn:8013/dtstatistic/common"
plaintext = '{"lx":"GetZbkzjbaxxList","uid":"","xzbm":"","currentpage":1,"pagesize":15,"tj":"","fnumber":""}'

data = {
    "params": encrypt_text(plaintext)
}
data = json.dumps(data, separators=(',', ':'))
response = requests.post(url, headers=headers, data=data, verify=False)
print()
