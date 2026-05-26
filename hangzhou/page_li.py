import requests
import tls_client

session = tls_client.Session(client_identifier="chrome_106")

headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
cookies = {
    "_c_WBKFRo": "qMFY1vmDH1IMNx1PwQNIcoL0KNcvHWodAYvsG2Xo",
    "_nb_ioWEgULi": "",
    "Hm_lvt_bbb8b9db5fbc7576fd868d7931c80ee1": "1758157467,1758503069,1758503548,1758508825",
    "HMACCOUNT": "C1AE35F482A14BB9",
    "adviceTipFlag": "0",
    "_dx_uzZo5y": "8667775c33ad7637878f0c4faaeed3b8db10f5e69c6e86f768a817f4e1d1f0cc470f2ccc",
    "_dx_FMrPY6": "68cb5acbZjswJmMBtOotjmFkAVQyay1JapSJLQk1",
    "as_app_c86bd64a579b675ba6169b88307aa21a": "68cb5acbZjswJmMBtOotjmFkAVQyay1JapSJLQk1",
    "capitalFlag": "0",
    "as_app_00a41190455af9f0a7381203bb5b23dd": "68cb5acbZjswJmMBtOotjmFkAVQyay1JapSJLQk1",
    "__qc_wId": "200",
    "pgv_pvid": "6819773133",
    "ad_footer": "ad_footer",
    "JSESSIONID": "9DAAD923975D5A89095D3E5A8FEFAD16",
    "acw_tc": "1a0c384f17586781364182336e91bb26fcffe9a2e43e5715ac8df27cc5272e",
    "acw_sc__v3": "68d34c7b2c3fb500bb782eb526698b607c56ad11",
    "Hm_lpvt_bbb8b9db5fbc7576fd868d7931c80ee1": "1758678304",
    "_as_captcha_vid": "779E603A48B020BEA4A54906F2E81D316C3EADDF96FA4940DC52B9FF808D9F92FEC626E8D2F5415472DDCC070599EC76E00F06DD791755827C1770C241E99C00DF50A502A53D1A43CFDC665EEF7196BC",
    "ssxmod_itna": "1-YqUx2Dc7D=G=YY5i7KYjDIx43qQKUx0dGM9Deq7tDRDFqApxDH0_=0Wq=YiD0EhG5KD0jiYNhh87Y5D/be4GzDiuPGhDBWYHdtIMviP3CFDRR3qeSn7SuEcGhO89H7X9o1cPwue=RpDU4GnD0=QKYmP4xGGU4GwDGoD34DiDDpLD03Db4D_nWrD7ORQMluokCqDQ4GyDiUt9BWDA8RKKRbhDDNhBaYqKGvPDYpogQ0FZDDS0GTqQ7bDjqPD/4hEP8bDGw8LPbWtO9OhOf2aHPGuDG67cC0t_2bbZWrhqOGPBdrmDteeC4qq0qYWeimYQWeGYihDx4e4QjqzCGGGxzmwiBvdK4DDaYjiKNn4QGY35SFym8yM4rPH0DKqN9uDQiCSvxe4xBcxi4KRxeVri7GriiVjiqFDxKD4tn/GGDD",
    "ssxmod_itna2": "1-YqUx2Dc7D=G=YY5i7KYjDIx43qQKUx0dGM9Deq7tDRDFqApxDH0_=0Wq=YiD0EhG5KD0jiYNhh87YeDA4rDohsDF2iqYTh4GNhTrW6xXP8hO73NjdQi92n5THGhZ4yEPbKuDB=I_xxOjK0jlYuQLSkjUQGv/KG6f7eweNLNgWn=emuPu9Qb5V8T/YmtH04qdv8Ty8idi5DqedQcqpmQxT1hYcCx4b=_3oThO5YR2COAOTDBRlpU81hXixUdHSZWOap54nbXx/RxO=70VChtSzGjz=iXLhE3vvWW=gnQYUuPiODtR=LLhFw804qLrNf8DdBNzkFtw58hD08T0b=CwWSot8x_IOxtbN/T37mteLNL2DeO39dFLLzPTddfHiAHYnhQSaZOky8iKqdpkaP_rkRsKqF1g5BhN/kziQYvOxSe_2xtyLxaWzBgv_j16xsxp=Z4Kr_C/oa7YbLET/8CP8GqqtlAh0G1FkQ0SGwnhaOiREmGENygd43mY07FuQZBrSArEL31ODK2FQ81MqNsrsq2F7ERyLETrhF/Llcu7hNS7QNCFQ348xhuRWyEYESFqmkMj4ZZUk_1IP_FwCcpOdD4NR10Wc7U0jRytwmPWWwEwUOQnQ2_LN9a1zxYP4u9PK72syqvCVSNkAv2jbVO5cUWkitbaiTWYxohiY=0YkTCgoeqG/Z5qg75lxG7G34zDxSNgqxPD"
}
url = "https://www.tmsf.com/newhouse/presell_33_605_28957729.htm"
response = session.get(url, headers=headers)

print(response.text)
print(response)