import hashlib

import requests
import ddddocr

from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import base64
import execjs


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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://hljcg.hlj.gov.cn/gpcms/rest/web/v2/index/getVerify"
img_res = requests.get(url, headers=headers)

img_code = ocr.classification(img_res.content)


headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
    "url": "/gpcms/rest/web/v2/info/selectInfoForIndex"
}

url = "https://hljcg.hlj.gov.cn/gpcms/rest/web/v2/info/selectInfoForIndex"
params = {
    "title": "",
    "region": "",
    "siteId": "94c965cc-c55d-4f92-8469-d5875c68bd04",
    "channel": "c5bff13f-21ca-4dac-b158-cb40accd3035",
    "currPage": "1",
    "pageSize": "10",
    "noticeType": "00101",
    "cityOrArea": "",
    "purchaseManner": "",
    "openTenderCode": "",
    "purchaser": "",
    "agency": "",
    "purchaseNature": "",
    "operationStartTime": "",
    "operationEndTime": "",
    "verifyCode": img_code,
    "selectTimeName": "noticeTime",
}


with open('./md_en.js', 'r', encoding='utf-8') as f:
    js_code = f.read()

time_sign = execjs.compile(js_code).call('get_sign_date')

time_str, sign = time_sign.split('-')
sign = hashlib.md5(sign.encode()).hexdigest()


def get_nsssjss():
    return rsa_enc(f"/freecms/rest/v1/notice/selectInfoMoreChannel.do$${time_str}")


def rsa_enc(message):
    ak = "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCS2TZDs5+orLYCL5SsJ54+bPCV\ns1ZQQwP2RoPkFQF2jcT0HnNNT8ZoQgJTrGwNi5QNTBDoHC4oJesAVYe6DoxXS9Nl\ns8WbGE8ZNgOC5tVv1WVjyBw7k2x72C/qjPoyo/kO7TYl6Qnu4jqW/ImLoup/nsJp\npUznF0YgbyU/dFFNBQIDAQAB"
    rsa_key = RSA.importKey("-----BEGIN PUBLIC KEY-----\n" + ak + "\n-----END PUBLIC KEY-----")
    cipher = PKCS1_v1_5.new(rsa_key)  # 创建用于执行pkcs1_v1_5加密或解密的密码
    cipher_text = base64.b64encode(cipher.encrypt(bytes(message, encoding='utf-8')))
    return cipher_text.decode('utf-8')

headers.update({"nsssjss": get_nsssjss(), 'sign': sign, 'time': time_str})

response = requests.get(url, headers=headers, params=params)
print()