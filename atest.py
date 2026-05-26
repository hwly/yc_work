import hashlib
import requests
import ddddocr
import time
from hashlib import md5

session = requests.session()

session.get('https://zfcg.czt.fujian.gov.cn/maincms-web/xmgg?titleType=xmgg')

img_url = 'https://zfcg.czt.fujian.gov.cn/gpcms/rest/web/v2/index/getVerify'
img_resp = session.get(img_url)

ocr = ddddocr.DdddOcr()

img_code = ocr.classification(img_resp.content)

with open("test.jpg", "wb") as f:
    f.write(img_resp.content)


def sha1_encrypt(data):
    """SHA1 加密函数"""
    # 创建 SHA1 哈希对象
    sha1 = hashlib.sha1()

    # 更新哈希对象（输入必须是字节数据）
    sha1.update(data.encode('utf-8'))

    # 获取十六进制摘要
    return sha1.hexdigest()

sign_time = int(time.time() * 1000)

# 使用示例
text = f'{sign_time}_/gpcms/rest/web/v2/info/selectInfoForIndex_bosssoft_platform_095285'
# text = f'1749729496663_/gpcms/rest/web/v2/info/selectInfoForIndex_bosssoft_platform_095285'

hashed = sha1_encrypt(text)
print(f"SHA1 哈希值: {hashed}")

hashed_md = md5(hashed.encode()).hexdigest()

url = 'https://zfcg.czt.fujian.gov.cn/gpcms/rest/web/v2/info/selectInfoForIndex'

headers = {
  "Accept": "*/*",
  "Accept-Language": "zh-CN,zh;q=0.9",
  "Connection": "keep-alive",
  "Sec-Fetch-Dest": "empty",
  "Sec-Fetch-Mode": "cors",
  "Sec-Fetch-Site": "same-origin",
  "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
  "sec-ch-ua-mobile": "?0",
  "nsssjss": "b4gzk0mRnUrpz3l3nFAKFGhuOggV3CCD3nRXulN3CZASednyNwdErwqqcWt1bcvqhGuLIUFtZaRsMeV0pyvtsLfnpQscZCaOMzICO4KjOai0n318CKL24/qpTu2DPml+icnC4KY6GDx1/j9rqebdTwpk/m/s3mkuxBcWxX2bQRk=",
  "sign": hashed_md,
  "time": str(sign_time),
  "url": "/gpcms/rest/web/v2/info/selectInfoForIndex"
}

params={
  "title": "",
  "region": "",
  "siteId": "d36a6e8b-4363-4b52-a00b-79ca47033923",
  "channel": "f582600e-065d-4f35-8966-48a33fa93863",
  "currPage": "1",
  "pageSize": "10",
  "noticeType": "59,001056,00101,001062,001051,001031,001032,001021,001022,001023,001024,001025,001026,001029,001004,001006,001054,001033,00105K,001054",
  "cityOrArea": "",
  "purchaseManner": "",
  "openTenderCode": "",
  "purchaser": "",
  "agency": "",
  "purchaseNature": "",
  "operationStartTime": "",
  "operationEndTime": "",
  "organizationForm": "!4",
  "verifyCode": img_code,
  "selectTimeName": "",
}


# 发送GET请求
response = session.get(url, headers=headers, params=params)

print(response.text)

