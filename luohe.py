import re
import time

import tls_client

session = tls_client.Session(client_identifier="chrome_106")


headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://www.tmsf.com",
    "Pragma": "no-cache",
    "Referer": "https://www.tmsf.com/",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Not;A=Brand\";v=\"99\", \"Google Chrome\";v=\"139\", \"Chromium\";v=\"139\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
cookies = {
    "b61f24991053b634_gr_session_id": "50749913-9e16-407d-ad00-923046b61373",
    "b61f24991053b634_gr_session_id_sent_vst": "50749913-9e16-407d-ad00-923046b61373",
    "acw_tc": "0aef82d717572997313044857ee3d459e1d822b6d62762d64224a5a13c4f2e",
    "JSESSIONID": "F6DF5066EFA705089023F5F64C089DB6",
    "Hm_lvt_bbb8b9db5fbc7576fd868d7931c80ee1": "1757299733",
    "HMACCOUNT": "921B703CFF19D753",
    "gr_user_id": "e1b08a5b-ac6e-4757-b77b-dcef961729dd",
    "adviceTipFlag": "0",
    "ad_footer": "ad_footer",
    "_c_WBKFRo": "kiGrWwqZvrCrXwcSXaZeN60idTeH5zfUbFl3hfES",
    "_nb_ioWEgULi": "",
    "acw_sc__v3": "68be4478b43c09ea8e031830339477f547ea86fb",
    "Hm_lpvt_bbb8b9db5fbc7576fd868d7931c80ee1": "1757299839",
    "ssxmod_itna": "1-YqUx2Dc7D=G=YY5i7KYjDIx43qQKUx0dGM9Deq7tDRDFqApxDH0_=DG26T=nGDh7GPDBGoY_Ph4RqDso4xiNDAg40iDC3mLP462Lxxk3WnjDeqlU7LE=U=xh7EOYdaLURDMj6vzZ_UYS4GLDY=DCLAii4GGj4GwDGoD34DiDDPLD03Db4D_nWrD7ORQMluokCqDQ4GyDiUt9BWDA8RK00Kd6xDljEHkQ7DhFDGWImuxkcqDAqqt=0Gox0tWDBdeAKHDGLSL6rWtk/ghHf2aHPGuDG67cj0t_2bbZW2hT8hpKDEU4teBQDqqYeYB5iGeQB54Yex8qYiGiCikAh5Ceh0winpunPDDcq2ibU7_QGY35SFym8yM4rPxBbF0DATTATVUx7j2xS_5M2N44eeKKn0DSvP804D444S/GGDD",
    "ssxmod_itna2": "1-YqUx2Dc7D=G=YY5i7KYjDIx43qQKUx0dGM9Deq7tDRDFqApxDH0_=DG26T=nGDh7GPDBGoY_Ph4K4DWhilqExidDjbqYYA/m04DlxuKaHeA_29y__hW/jd5_M2/d_x_27AlGXd07XUgX4bjxf4i7YqIfiAhD5WdYS4X00GDh_lK2fWtqKDNH7iYgRRPh0kGKef6eSuGKSu0F2whVWcDl3aty4kGjUkXRARDhlbH23j6Pllaq9Lx63wOH0YWQ=W0cQQ=ER6GGN/LBj=HtqKNq1IQtoYbRzZjtqKSUfRnzS3QlYDRN2XiqB2KPhDDn3qYQ/GaxjDHfG5exjRFhYe97_aeql05DOYlrqqA_WlsWnK4D"
}
_ = []
url = "https://www.tmsf.com/newhouse/transactionDynamic_presaleapproval.htm"
for page in range(1, 11):
    data = {"page": str(page)}
    response = session.post(url, headers=headers, cookies=cookies, data=data)
    resp = re.findall(r'(/newhouse/transactionDynamic_approvaldetail.*?)"', response.text)
    _.append(resp)

print(_)