import base64
import time

import ddddocr
import requests
import json
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import base64
import os

def aes_ecb_encrypt(plaintext, key) -> bytes:
    """
    AES-ECB加密
    :param plaintext: 明文字节数据
    :param key: 密钥字节数据(16/24/32字节对应AES-128/192/256)
    :return: Base64编码的加密结果
    """
    plaintext = plaintext.encode('utf-8')
    key = key.encode('utf-8')
    # 验证密钥长度
    if len(key) not in [16, 24, 32]:
        raise ValueError("密钥长度必须为16/24/32字节")

    # 创建AES-ECB加密器
    cipher = AES.new(key, AES.MODE_ECB)

    # 填充并加密数据
    padded_data = pad(plaintext, AES.block_size)
    ciphertext = cipher.encrypt(padded_data)

    return base64.b64encode(ciphertext).decode('utf-8')

ocr = ddddocr.DdddOcr(show_ad=False, det=False)

headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json;charset=UTF-8",
    "Origin": "https://jgycx.ynjzjgcx.com",
    "Pragma": "no-cache",
    "Referer": "https://jgycx.ynjzjgcx.com/webHtml/pub/index.html?n=pub&t=1677643173737",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
    "captchaVerification": "GvdaVOQfksHgSnFbq1OPNGO9BV4DldQ+H87dJibIvQcjRuiaO6AdjHYIcjnDjn1NNpmsRGfWxIcj5Aca6baT/Q==",
    "sec-ch-ua": "\"Not;A=Brand\";v=\"99\", \"Google Chrome\";v=\"139\", \"Chromium\";v=\"139\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://jgycx.ynjzjgcx.com/captcha/get"
data = {
    "captchaType": "blockPuzzle"
}
data = json.dumps(data, separators=(',', ':'))
img_resp = requests.post(url, headers=headers, data=data).json().get('repData')
jigsaw_img = img_resp.get('jigsawImageBase64')
orig_img = img_resp.get('originalImageBase64')
secret_key = img_resp.get('secretKey')
token_ = img_resp.get('token')

jigsaw_img = base64.b64decode(jigsaw_img)
orig_img = base64.b64decode(orig_img)

img_slide = ocr.slide_match(jigsaw_img, orig_img)
img_slide_widget = img_slide.get('target')[0]
widget_ = '{"x":%s,"y":5}' % str(img_slide_widget)
img_encode = aes_ecb_encrypt(widget_, key=secret_key)

time.sleep(1)

check_url = "https://jgycx.ynjzjgcx.com/captcha/check"
data = {
    "captchaType": "blockPuzzle",
    "pointJson": img_encode,
    "token": token_
}
data = json.dumps(data, separators=(',', ':'))
check_resp = requests.post(check_url, headers=headers, data=data)

verification_ = f'{token_}---{widget_}'
verification_en = aes_ecb_encrypt(verification_, key=secret_key)

headers = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "https://jgycx.ynjzjgcx.com",
    "Pragma": "no-cache",
    "Referer": "https://jgycx.ynjzjgcx.com/webHtml/pub/index.html?n=pub&t=1677643173737",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "captchaVerification": verification_en,
    "sec-ch-ua": "\"Not;A=Brand\";v=\"99\", \"Google Chrome\";v=\"139\", \"Chromium\";v=\"139\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://jgycx.ynjzjgcx.com/web/pro/getTenderingNoticeList"
data = {
    "pageNo": "1",
    "pageSize": "20",
    "key": "",
}
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)

