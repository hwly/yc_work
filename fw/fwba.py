import requests
import re
session = requests.Session()

headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "http://tjgp.cz.tj.gov.cn",
    "Pragma": "no-cache",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest"
}

url = "http://tjgp.cz.tj.gov.cn/portal/topicView.do"
params = {
    "method": "view",
    "view": "Infor",
    "id": "1662",
    "ver": "2",
    "st": "1",
}
resp = requests.get(url, headers=headers, params=params, verify=False)
tokens = re.search(r'name="tokken" value=\'(.*?)\'', resp.text).group(1)

url = "http://tjgp.cz.tj.gov.cn/portal/topicView.do"
data = {
    "method": "view",
    "tokens": tokens,
    "page": "2",
    "id": "1994",
    "step": "1",
    "view": "Infor",
    "ldateQGE": "",
    "ldateQLE": ""
}
response = requests.post(url, headers=headers, data=data, verify=False)
tokens = re.search(r'name="tokken" value=\'(.*?)\'', response.text).group(1)

headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "http://tjgp.cz.tj.gov.cn",
    "Pragma": "no-cache",
    "Referer": "http://tjgp.cz.tj.gov.cn/portal/topicView.do?method=view&view=Infor&id=1994&ver=2&stmp=1760614437793",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest"
}
cookies = {
    "JSESSIONID": "B860D10B6E09D91576272F1B44392CF8",
    "TOPAPP_COOKIE": "040770406200405e"
}
url = "http://tjgp.cz.tj.gov.cn/portal/topicView.do"
data = {
    "method": "view",
    "tokens": tokens,
    "page": "2",
    "id": "1994",
    "step": "1",
    "view": "Infor",
    "ldateQGE": "",
    "ldateQLE": ""
}
response = requests.post(url, headers=headers, data=data, verify=False)

print(response.text)
print(response)