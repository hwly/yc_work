import json

import requests


headers = {
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "User-Agent": "PostmanRuntime-ApipostRuntime/1.1.0"
}
_proxy = requests.get('http://172.18.255.7:8081/crawler/proxy_pin_zan/').text

url = "http://159.75.238.163:5551/captcha"
data = {"appkey": "c86bd64a579b675ba6169b88307aa21a", "IP":_proxy, "referrer": "", "href": "", "key": "wlbniubi", "proxy_type": "" }
resp = requests.post(url, headers=headers, data=json.dumps(data)).json()
token_ = resp.get('data').get('dxInfo')[0].get('token')


headers = {
    "Accept": "text/html, */*; q=0.01",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "multipart/form-data; boundary=----WebKitFormBoundaryKzzwhMWDkJlCMoiR",
    "Origin": "https://www.tmsf.com",
    "Pragma": "no-cache",
    "Referer": "https://www.tmsf.com/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = 'https://www.tmsf.com/newhouse/NewPropertyHz_showbox.jspx'
params = {
    "decode__1210": "28178cb220-PU0UgTETHTf6Z6j68d60w7Tn6PSgST9rzTpITlU3pkWig_jxjP=9lPUjQ4UX5=x4TbBgLO9TJyJtTJiTaTkyiTR6g_T1x3gkTPzYSTLTPrTu6J_nTquQMWTkn0JwT0cJ8bttxW0T133bLTOwYl1j/TiyToHUP3fIS=Jd397Xvl863UMWidJJiXPQi0k6iKlT"
}
cookies = {
    "acw_sc__v2": "197d84838-b2a412e12f40cb8a2339479c8f72cf7b777f9c216420434528",
    "acw_sc__v3": "68d1f327b67162774a89a832656b79cb676a8ff8",
}
data = {
    "buildingid": "12797711",
    "presellid": "12797605",
    "sid": "330184",
    "area": "",
    "allprice": "",
    "housestate": "",
    "housetype": "",
    "verifyFlag": False,
    "token": token_,
}
response = requests.post(url, headers=headers, params=params, data=data, cookies=cookies)

print(response.text)
print(response)