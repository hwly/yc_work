from difflib import SequenceMatcher

def is_similar(a, b, threshold=0.8):
    if a == b:
        return True
    return SequenceMatcher(None, a, b).ratio() >= threshold

def deduplicate_keep_longest_ordered(text, sep='★', threshold=0.8):
    '''
    先分组（相似项为一组），每组选最长的一个，然后按照该组在原列表中的首次出现位置排序
    '''
    parts = text.split(sep)
    if len(parts) <= 1:
        return text

    groups = []          # 每个组是一个列表，存放该组的元素
    group_index = {}     # 元素索引 -> 组ID
    for i, p in enumerate(parts):
        # 查找该元素是否与某个已存在的组相似
        found_group = None
        for gid, group in enumerate(groups):
            # 只要与组内任意一个元素相似，就归入该组
            if any(is_similar(p, member, threshold) for member in group):
                found_group = gid
                break
        if found_group is not None:
            groups[found_group].append(p)
            group_index[i] = found_group
        else:
            groups.append([p])
            group_index[i] = len(groups) - 1

    longest_per_group = {}
    for gid, group in enumerate(groups):
        longest_per_group[gid] = max(group, key=len)
    seen_groups = set()
    result_parts = []
    for i, p in enumerate(parts):
        gid = group_index[i]
        if gid not in seen_groups:
            result_parts.append(longest_per_group[gid])
            seen_groups.add(gid)
    return sep.join(result_parts)

# 测试
s = '2012090238★2012090238号★2012090238号★238号'
print(deduplicate_keep_longest_ordered(s))
# 输出: '2012090238号★238号'