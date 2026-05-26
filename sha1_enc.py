import hashlib
from hashlib import md5

def sha1_encrypt(data):
    """SHA1 加密函数"""
    # 创建 SHA1 哈希对象
    sha1 = hashlib.sha1()

    # 更新哈希对象（输入必须是字节数据）
    sha1.update(data.encode('utf-8'))

    # 获取十六进制摘要
    return sha1.hexdigest()

data = "1758620839191_/gpcms/rest/web/v2/info/selectInfoForIndex_bosssoft_platform_095285"
sha1_en = sha1_encrypt(data)
print()