import hashlib
import random
import time
import requests
import json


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
    "pageNo": 2,
    "pageSize": 10,
    "totals": 17963,
    "openConvert": False
}

m = 'Bg5Wj$3UaYf'

rv = "zxcvbnmlkjhgfdsaqwertyuiop0987654321QWERTYUIOPLKJHGFDSAZXCVBNM"

h = ''.join(random.sample(rv, 16))

_timestamp = int(time.time() * 1000)
signature = get_signature(params_data, h, _timestamp)
signatures = get_signatures(h, _timestamp)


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
    "X-Dgi-Req-Nonce": h,
    "X-Dgi-Req-Signature": signature,
    "X-Dgi-Req-Signatures": signatures,
    "X-Dgi-Req-Timestamp": str(_timestamp),
    "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://zbtb.gd.gov.cn/ztbjg-portal/center/notice/search"

data = json.dumps(params_data, separators=(',', ':'))
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)