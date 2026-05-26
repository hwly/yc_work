import re

# 常见的复姓列表
COMPOUND_SURNAMES = {
    '欧阳', '上官', '司马', '诸葛', '司徒', '司空', '公孙', '东方', '皇甫', '尉迟',
    '公羊', '澹台', '申屠', '太叔', '轩辕', '令狐', '钟离', '宇文', '长孙', '慕容',
    '司寇', '仲孙', '司城', '仲长', '子书', '子桑', '即墨', '达奚', '淳于', '单于',
    '太史', '仲尼', '端木', '仲由', '南宫', '东郭', '东宫', '子夏', '公西', '公冶',
    '公羊', '公良', '左丘', '左师', '东里', '东门', '西门', '南门', '北门', '中门'
}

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


def separate_names(input_str):
    """
    根据中文姓名规则分隔连续的姓名

    Args:
        input_str: 包含连续姓名的字符串，可能有多余空格

    Returns:
        分隔后的姓名字符串，使用分号分隔
    """
    # 1. 清理多余的空格，只保留单个空格
    cleaned = re.sub(r'\s+', '', input_str)

    if not cleaned:
        return ""

    names = []
    i = 0
    n = len(cleaned)

    while i < n:
        # 尝试识别复姓（2个字符）
        if i + 1 < n:
            possible_surname = cleaned[i:i + 2]
            if possible_surname in COMPOUND_SURNAMES:
                # 复姓后面至少有一个字作为名字
                if i + 2 < n:
                    # 寻找下一个姓氏的位置
                    j = i + 2
                    while j < n:
                        # 检查是否遇到新的姓氏
                        if j + 1 < n and cleaned[j:j + 2] in COMPOUND_SURNAMES:
                            # 找到新的复姓，当前姓名结束
                            names.append(cleaned[i:j])
                            i = j
                            break
                        elif cleaned[j] in COMMON_SURNAMES:
                            # 找到新的单姓，当前姓名结束
                            names.append(cleaned[i:j])
                            i = j
                            break
                        j += 1
                    else:
                        # 没有找到下一个姓氏，剩余部分都是当前姓名
                        names.append(cleaned[i:])
                        break
                else:
                    # 复姓后面只有一个字，作为名字
                    names.append(cleaned[i:])
                    break

        # 尝试识别单姓（1个字符）
        if cleaned[i] in COMMON_SURNAMES:
            # 单姓后面至少有一个字作为名字
            if i + 1 < n:
                # 寻找下一个姓氏的位置
                j = i + 1
                while j < n:
                    # 检查是否遇到新的姓氏
                    if j + 1 < n and cleaned[j:j + 2] in COMPOUND_SURNAMES:
                        # 找到新的复姓，当前姓名结束
                        names.append(cleaned[i:j])
                        i = j
                        break
                    elif cleaned[j] in COMMON_SURNAMES:
                        # 找到新的单姓，当前姓名结束
                        names.append(cleaned[i:j])
                        i = j
                        break
                    j += 1
                else:
                    # 没有找到下一个姓氏，剩余部分都是当前姓名
                    names.append(cleaned[i:])
                    break
            else:
                # 单姓后面没有字，可能是单字姓名
                names.append(cleaned[i:])
                break
        else:
            # 不是常见姓氏，可能是名字的一部分，继续向前
            i += 1

    return "；".join(names)


# 测试示例
test_cases = [
    '黄郑思远',
    '唐 一 元 张 述 英唐 俊杰',
    '曾利 权曾 烨 张淑 文'
]

print("测试结果：")
for test in test_cases:
    result = separate_names(test)
    print(f"输入: '{test}'")
    print(f"输出: '{result}'")
    print()
