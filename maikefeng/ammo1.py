from gmssl import sm3, func
import binascii

def sm3_hash(data):

    if isinstance(data, str):
        data = data.encode('utf-8')

    # 计算SM3哈希值
    hash_hex = sm3.sm3_hash(func.bytes_to_list(data))
    return hash_hex

# 使用示例
if __name__ == '__main__':
    # 测试数据
    test_data = '{"KeyWord":"","Page":2,"Rows":20}BEC676E225AB6420BBA6BE4707D2CEDE'

    # 计算SM3哈希
    hash_result = sm3_hash(test_data)
    print(f"原始数据: {test_data}")
    print(f"SM3哈希值: {hash_result}")
