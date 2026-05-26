import time

import ddddocr
import requests
import hashlib
from hashlib import md5
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import base64

ocr = ddddocr.DdddOcr(show_ad=False)

headers = {
    "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Sec-Fetch-Dest": "image",
    "Sec-Fetch-Mode": "no-cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
img_url = "https://www.ccgp-gansu.gov.cn/gpcms/rest/web/v2/index/getVerify"

img_resp = requests.get(url=img_url, headers=headers, verify=False)
img_result = ocr.classification(img_resp.content)


def sha1_encrypt(data):
    """SHA1 加密函数"""
    sha1 = hashlib.sha1()
    sha1.update(data.encode('utf-8'))
    return sha1.hexdigest()

time_str = int(time.time() * 1000)
e = f'{time_str}_/gpcms/rest/web/v2/info/selectInfoForIndex_bosssoft_platform_095285'
sign_ = sha1_encrypt(e)
sign = md5(sign_.encode('utf-8')).hexdigest()


def get_nsssjss(time_str):
    return rsa_enc(f"/gpcms/rest/web/v2/info/selectInfoForIndex$${time_str}")


def rsa_enc(message):
    ak = "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCS2TZDs5+orLYCL5SsJ54+bPCV\ns1ZQQwP2RoPkFQF2jcT0HnNNT8ZoQgJTrGwNi5QNTBDoHC4oJesAVYe6DoxXS9Nl\ns8WbGE8ZNgOC5tVv1WVjyBw7k2x72C/qjPoyo/kO7TYl6Qnu4jqW/ImLoup/nsJp\npUznF0YgbyU/dFFNBQIDAQAB"
    rsa_key = RSA.importKey("-----BEGIN PUBLIC KEY-----\n" + ak + "\n-----END PUBLIC KEY-----")
    cipher = PKCS1_v1_5.new(rsa_key)  # 创建用于执行pkcs1_v1_5加密或解密的密码
    cipher_text = base64.b64encode(cipher.encrypt(bytes(message, encoding='utf-8')))
    return cipher_text.decode('utf-8')

nsssjss_ = get_nsssjss(time_str)


headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "nsssjss": nsssjss_,
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
    "sign": sign,
    "time": str(time_str),
    "url": "/gpcms/rest/web/v2/info/selectInfoForIndex"
}
url = "https://www.ccgp-gansu.gov.cn/gpcms/rest/web/v2/info/selectInfoForIndex"
params = {
    "title": "",
    "region": "",
    "siteId": "793f8fcd-77c4-4c76-9ce6-9de8deddee8d",
    "channel": "c5bff13f-21ca-4dac-b158-cb40accd3035",
    "currPage": "1",
    "pageSize": "10",
    "noticeType": "00101",
    "regionCode": "",
    "cityOrArea": "",
    "purchaseManner": "",
    "openTenderCode": "",
    "purchaser": "",
    "agency": "",
    "purchaseNature": "",
    "operationStartTime": "",
    "operationEndTime": "",
    "verifyCode": img_result,
}
response = requests.get(url, headers=headers, params=params, verify=False)

print(response.text)
print(response)