import hashlib
import random
import time
import requests
import json


from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

import ddddocr
import base64


def get_signature(params_data: dict, _nonce: str, _timestamp: int):
    c = 'Bg5Wj$3UaYf'
    p_data = dict(sorted(params_data.items(), key=lambda k: k[0]))
    p_list = []
    for key, value in p_data.items():
        if str(value) == 'False':
            value = 'false'
        p_list.append(f'{key}={value}')
    p_str = "&".join(p_list)
    enc_str = _nonce + c + p_str + str(_timestamp)
    _sha256 = hashlib.sha256()
    _sha256.update(enc_str.encode('utf-8'))
    return _sha256.hexdigest()


def get_signatures(_nonce: str, _timestamp: int, p_str=''):
    c = 'Bg5Wj$3UaYf'
    enc_str = _nonce + c + p_str + str(_timestamp)
    _sha256 = hashlib.sha256()
    _sha256.update(enc_str.encode('utf-8'))
    return _sha256.hexdigest()


def get_nonce():
    rv = "zxcvbnmlkjhgfdsaqwertyuiop0987654321QWERTYUIOPLKJHGFDSAZXCVBNM"
    nonce = ''.join(random.sample(rv, 16))
    return nonce


def crypto_encrypt(data, key="XwKsGlMcdPMEhR1B"):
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


det = ddddocr.DdddOcr(det=False, show_ad=False)


params_data = {
    "type": "trading-type",
    "publishStartTime": "",
    "publishEndTime": "",
    "keyword": "",
    "thirdType": "",
    "siteCode": "44",
    "secondType": "A",
    "projectType": "",
    "dateType": "",
    "dataSource": "",
    "isLegitimateProject": "",
    "searchType": "pf",
    "total": 17963,
    "pageNo": 20,
    "pageSize": 10,
    "totals": 17963,
    "openConvert": False
}



nonce = get_nonce()
_timestamp = int(time.time() * 1000)
signature = get_signature(params_data, nonce, _timestamp)
signatures = get_signatures(nonce, _timestamp)


headers = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Origin": "https://zbtb.gd.gov.cn",
    "Pragma": "no-cache",
    "Referer": "https://zbtb.gd.gov.cn/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "Vtoken": "0",
    "X-Dgi-Req-App": "ztbjg-portal",
    "X-Dgi-Req-Nonce": nonce,
    "X-Dgi-Req-Signature": signature,
    "X-Dgi-Req-Signatures": signatures,
    "X-Dgi-Req-Timestamp": str(_timestamp),
    "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}

img_url = "https://zbtb.gd.gov.cn/ztbjg-portal/center/captch-portal/get"
data = {
    "captchaType": "blockPuzzle"
}
data = json.dumps(data, separators=(',', ':'))
img_result = requests.post(img_url, headers=headers, data=data).json()

module_sm = img_result['data']['repData']['jigsawImageBase64']
module_big = img_result['data']['repData']['originalImageBase64']
token_ = img_result['data']['repData']['token']
secret_key = img_result['data']['repData']['secretKey']


target_bytes = base64.b64decode(module_sm)
background_bytes = base64.b64decode(module_big)
img_slide = det.slide_match(target_bytes, background_bytes)
img_slide_widget = img_slide.get('target')[0]

widget_ = '{"x":%s,"y":5}' % str(img_slide_widget)

img_encode = crypto_encrypt(widget_, key=secret_key)

nonce = get_nonce()
_timestamp = int(time.time() * 1000)
signature = get_signature(params_data, nonce, _timestamp)
signatures = get_signatures(nonce, _timestamp)

headers = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Origin": "https://zbtb.gd.gov.cn",
    "Pragma": "no-cache",
    "Referer": "https://zbtb.gd.gov.cn/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "X-Dgi-Req-App": "ztbjg-portal",
    "X-Dgi-Req-Nonce": nonce,
    "X-Dgi-Req-Signature": signature,
    "X-Dgi-Req-Signatures": signatures,
    "X-Dgi-Req-Timestamp": str(_timestamp),
    "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://zbtb.gd.gov.cn/ztbjg-portal/center/captch-portal/check"
data = {
    "captchaType": "blockPuzzle",
    "pointJson": img_encode,
    "token": token_
}
data = json.dumps(data, separators=(',', ':'))
img_resp = requests.post(url, headers=headers, data=data).json()

time.sleep(1)

data = {
    "type": "trading-type",
    "publishStartTime": "",
    "publishEndTime": "",
    "keyword": "",
    "thirdType": "",
    "siteCode": "44",
    "secondType": "A",
    "projectType": "",
    "dateType": "",
    "dataSource": "",
    "isLegitimateProject": "",
    "searchType": "pf",
    # "total": 16543,
    "pageNo": 13,
    "pageSize": 10,
    # "totals": 16543,
    "openConvert": False
}
nonce = get_nonce()
_timestamp = int(time.time() * 1000)
signature = get_signature(data, nonce, _timestamp)
signatures = get_signatures(nonce, _timestamp)

headers = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Origin": "https://zbtb.gd.gov.cn",
    "Pragma": "no-cache",
    "Referer": "https://zbtb.gd.gov.cn/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "Vtoken": token_,
    "X-Dgi-Req-App": "ztbjg-portal",
    "X-Dgi-Req-Nonce": nonce,
    "X-Dgi-Req-Signature": signature,
    "X-Dgi-Req-Signatures": signatures,
    "X-Dgi-Req-Timestamp": str(_timestamp),
    "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://zbtb.gd.gov.cn/ztbjg-portal/center/notice/search"
data = json.dumps(data, separators=(',', ':'))
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)




