# 常见的单姓列表（前100个常见姓氏）
COMMON_SURNAMES = {
    '王', '李', '张', '刘', '陈', '杨', '黄', '赵', '吴', '周',
    '徐', '孙', '马', '朱', '胡', '郭', '何', '高', '林', '罗',
    '郑', '梁', '谢', '宋', '唐', '许', '韩', '冯', '邓', '曹',
    '彭', '曾', '肖', '田', '董', '袁', '潘', '于', '蒋', '蔡',
    '余', '杜', '叶', '程', '苏', '魏', '吕', '丁', '任', '沈',
    '姚', '卢', '姜', '崔', '钟', '谭', '陆', '汪', '范', '金',
    '石', '廖', '贾', '夏', '韦', '付', '方', '白', '邹', '孟',
    '熊', '秦', '邱', '江', '尹', '薛', '闫', '段', '雷', '侯',
    '龙', '史', '陶', '黎', '贺', '顾', '毛', '郝', '龚', '邵'
}

def split_names(input_str):
    """
    分隔连续的中文姓名
    
    Args:
        input_str: 包含连续姓名的字符串
    
    Returns:
        分隔后的姓名字符串，使用分号分隔
    """
    if not input_str:
        return ""
    
    names = []
    i = 0
    n = len(input_str)
    
    while i < n:
        # 检查当前字符是否是姓氏
        if input_str[i] in COMMON_SURNAMES:
            # 寻找下一个姓氏的位置
            j = i + 1
            # 至少需要一个字符作为名字
            found_surname = False
            while j < n:
                if input_str[j] in COMMON_SURNAMES:
                    # 找到下一个姓氏
                    # 检查当前名字的长度是否合理（至少2个字符）
                    if j - i >= 2:
                        names.append(input_str[i:j])
                        i = j
                        found_surname = True
                        break
                    else:
                        # 名字长度不足，继续查找下一个姓氏
                        j += 1
                else:
                    j += 1
            
            if not found_surname:
                # 没有找到下一个合理的姓氏，剩余部分都是当前姓名
                names.append(input_str[i:])
                break
        else:
            # 不是常见姓氏，可能是名字的一部分，继续向前
            i += 1
    
    return "；".join(names)

# 测试示例
test_cases = [
    '李金玉王声豪王声滕',
    '袁霞陈绍权陈援孙晓霞',
    '唐一元张述英唐俊杰',
    '曾利权曾烨张淑文',
    '王子江江熊石董文轩'
]

print("测试结果：")
for test in test_cases:
    result = split_names(test)
    print(f"输入: '{test}'")
    print(f"输出: '{result}'")
    print()

# 交互式输入
print("请输入连续的中文姓名：")
user_input = input().strip()
if user_input:
    result = split_names(user_input)
    print(f"\n分隔结果: '{result}'")
else:
    print("输入不能为空！")
