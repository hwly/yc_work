# encoding: utf-8
"""
MongoDB zkszrzyhghj_bdcdj -> parse html_text
提取: certificate_number, real_estate_located, house_type, parties
"""
import re
import json
import pymongo
from bs4 import BeautifulSoup

NAME_BAD = {
    "申请书", "不动产", "身份证", "所有权", "使用权", "通知单", "裁定书",
    "执行人", "申请人", "义务人", "被执行人", "权利人", "提供", "本单位",
    "不动产登记", "登记中心", "自然资源", "有限公司", "有限责任公司",
    "异议者", "通知书", "执行通", "异议", "逾期", "工作日", "公告之",
    "之日起", "满后为", "原证作", "申请补", "补发申", "将公告", "发新的",
    "无异议", "提出", "登记簿", "产权证", "权利类", "面积", "平方米",
    "房屋所", "共有权", "权证号", "已注销", "注销后", "共有证", "证遗失",
    "失补发", "补发证", "遗失补", "我单位", "向我", "如有", "没有",
    "原权证", "原土地", "原房产", "撤回", "重新", "第", "关于",
    "办理", "予以", "特此", "现予", "权利人", "新证", "即日起",
    "登记处", "行政", "执行裁", "生效法", "辅助",
    "所有", "同意", "请人申", "对申请", "申请人申", "请审", "请书",
    "和", "或", "等", "为", "其", "该", "本", "现", "经",
    "申请", "提出异议", "提出申请", "予以公告", "公告期满",
    "规定", "依法", "应当", "可以", "予以",
}

# 姓氏列表(用于校验人名)
SURNAMES = set("赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张"
              "孔曹严华金魏陶姜戚谢邹喻柏水窦章云苏潘葛奚范彭郎"
              "鲁韦昌马苗凤花方俞任袁柳酆鲍史唐费廉岑薛雷贺倪汤"
              "滕殷罗毕郝邬安常乐于时傅皮下齐康伍余元卜顾孟平黄"
              "和穆萧尹姚邵湛汪祁毛禹狄米贝明臧计伏成戴谈宋茅庞"
              "熊纪舒屈项祝董梁杜阮蓝闵席季麻强贾路娄危江童颜郭"
              "梅盛林刁钟徐邱骆高夏蔡田樊胡凌霍虞万支柯咎管卢莫"
              "经房裘缪干解应宗宣丁贲邓郁单杭洪包诸左石崔吉钮龚"
              "程嵇邢滑裴陆荣翁荀羊於惠甄曲家封芮羿储靳汲邴糜松"
              "井段富巫乌焦巴弓牧隗山谷车侯宓蓬全郗班仰秋仲伊宫"
              "宁仇栾暴甘钭厉戎祖武符刘景詹束龙叶幸司韶郜黎蓟薄"
              "印宿白怀蒲台从鄂索咸籍赖卓蔺屠蒙池乔阴郁胥能苍双"
              "闻莘党翟谭贡劳逄姬申扶堵冉宰郦雍卻璩桑桂濮牛寿通"
              "边扈燕冀郏浦尚农温别庄晏柴瞿阎充慕连茹习宦艾鱼容"
              "向古易慎戈廖庚终暨居衡步都耿满弘国文寇广禄阙东欧"
              "殳沃利蔚越夔隆师巩厍聂晁勾敖融冷訾辛阚那简饶空"
              "曾毋沙乜养鞠须丰巢关蒯相查后江红游竺权逯盖益桓"
              "公万俟司马上官欧阳夏侯诸葛闻人东方赫连皇甫尉迟公羊"
              "澹台公冶宗政濮阳淳于仲孙太叔申屠公孙乐正轩辕令狐"
              "钟离闾丘长孙慕容鲜于宇文司徒司空亓官司寇仉督子车"
              "颛孙端木巫马公西漆雕乐正壤驷公良拓拔夹谷宰父谷梁"
              "段干百里东郭南门呼延归海羊舌微生岳帅缑亢况后有琴"
              "梁丘左丘东门西门商牟佘佴伯赏南宫墨哈谯笪年爱阳佟")


def clean_text(soup):
    cont = soup.find("div", class_="knews01cont")
    if not cont:
        cont = soup
    # separator=" "  避免数字被合并
    text = cont.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text)
    return text


def is_id_number(s):
    return bool(re.match(r"^\d{6}(?:19|20)\d{2}[01]\d[0-3]\d\d{3}[\dXx]$", s))


def is_phone_number(s):
    return bool(re.match(r"^(?:03\d{2}|8\d{4})\d*$", s))


def is_year(s):
    return bool(re.match(r"^20\d{2}$", s))


def parse_certificate_number(text):
    """提取权证号, 多个用 ★ 分割"""
    pats = [
        r"不动产权[证证]号\s*[：:]\s*(\d{4,20})",
        r"不动产[权证]*证号\s*[：:]\s*(\d{4,20})",
        r"不动产权证\s*[：:]\s*(\d{4,20})",
        r"房屋[所共]有权证[号号]\s*[：:]\s*(\d{4,20})",
        r"土地[使用]*权证[号号]\s*[：:]\s*(\d{4,20})",
        r"证号为\s*[：:]*\s*(\d{4,20})",
        r"证号\s*[：:]*\s*(\d{4,20})",
        r"权证[号号]\s*[：:]*\s*(\d{4,20})",
        r"证书[号号]\s*[：:]*\s*(\d{4,20})",
        r"土地证[号号]\s*[：:]*\s*(\d{4,20})",
    ]
    certs = []
    for p in pats:
        for m in re.finditer(p, text):
            cert = m.group(1)
            if not is_id_number(cert) and not is_year(cert) and not is_phone_number(cert):
                if cert not in certs:
                    certs.append(cert)

    # 国用(XXXX)XX号 格式
    for m in re.finditer(r"国用[（(]\s*(\d{4})\s*[）)]\s*(\d{1,3})\s*号", text):
        cert = f"{m.group(1)}-{m.group(2)}"
        if cert not in certs:
            certs.append(cert)

    # 告字【XXXX】XXX号 格式
    for m in re.finditer(r"[告登]字[【\[]\s*(\d{4})\s*[】\]]\s*(\d{1,4})\s*号", text):
        cert = f"{m.group(1)}-{m.group(2)}"
        if cert not in certs:
            certs.append(cert)

    return "★".join(certs) if certs else ""


def parse_location(text):
    loc = ""
    for p in [
        r"位于\s*(.{5,100}?)(?:[，。,.]|不动|权证|房屋|面积|用途|证号|证书|原证|现权|该房|权证|号房)",
        r"坐落[于在]?\s*(.{5,100}?)(?:[，。,.]|不动|权证|房屋|面积|用途|证号)"
    ]:
        m = re.search(p, text)
        if m:
            loc = m.group(1).strip().rstrip("，,。.")
            break

    if not loc:
        return ""

    # 去掉空格
    loc = re.sub(r"\s{2,}", "", loc)

    # --- 切除脏后缀 ---
    # "的原XXX" 之后的内容
    loc = re.sub(r"\s*的原\s*.+$", "", loc)
    # "国用(XXXX)XX号" 之后的内容
    loc = re.sub(r"\s*国用[（(]\d{4}[）)]\d{1,3}号.*$", "", loc)
    # "国有土地使用证" 之后
    loc = re.sub(r"\s*国有土地使用证.*$", "", loc)
    # "办理" 之后
    loc = re.sub(r"\s*办理.*$", "", loc)
    # "土地证" 之后
    loc = re.sub(r"\s*土地证.*$", "", loc)
    # "位于" 开头去掉重复
    loc = re.sub(r"^位于\s*", "", loc)

    # 末尾 "的" 去掉
    loc = loc.rstrip("的")

    return loc.strip()


def parse_house_type(text):
    m = re.search(r"[用使]途\s*[：:]\s*([^，,。.\s]{1,10})", text)
    if m:
        return m.group(1)
    if re.search(r"商铺|商业|门面|营业", text):
        return "商业"
    if re.search(r"住宅|居住|商品房", text):
        return "住宅"
    return ""


def guess_role(text, name):
    idx = text.find(name)
    if idx < 0:
        return ""
    before = text[max(0, idx - 40):idx]
    after = text[idx + len(name):idx + len(name) + 40]

    if re.search(r"权利人|所有权人|抵押[权人]?|持证人|使用权人", before + after):
        return "权利人"
    if re.search(r"义务人|债务人", before + after):
        return "义务人"
    if re.search(r"协助|被执行[人]?|执行", before + after):
        return "被执行人"
    if re.search(r"被?继承[人承]", before + after):
        return "被继承人" if "被" in before else "继承人"
    if re.search(r"名下$|所有权", before):
        return "权利人"
    if re.search(r"申请人|申请补|向我单", before + after):
        return "申请人"
    if re.search(r"去世|死亡", before):
        return "被继承人"
    return ""


def is_valid_name(name):
    """校验是否为合法人名"""
    if len(name) < 2 or len(name) > 4:
        return False
    if name in NAME_BAD:
        return False
    # 人名不能包含这些字
    if re.search(r"[申请议异提告示知期日月年号和或等为与其该本现经订定]", name):
        return False
    # 首字应为姓氏候选
    if name[0] not in SURNAMES:
        return False
    return True


def extract_parties(text):
    parties = []
    seen_names = set()
    seen_pairs = set()

    # 1. 姓名 + 身份证
    pat = re.compile(
        r"([\u4e00-\u9fff]{2,4})"
        r"[^\w\d\u4e00-\u9fff]{0,4}"
        r"(\d{6}(?:19|20)\d{2}[01]\d[0-3]\d\d{3}[\dXx])"
    )
    for m in pat.finditer(text):
        name = m.group(1)
        num = m.group(2)
        if is_valid_name(name) and (name, num) not in seen_pairs:
            seen_pairs.add((name, num))
            seen_names.add(name)
            parties.append({
                "role": guess_role(text, name),
                "name": name,
                "number": num,
                "delete_time": 0,
            })

    # 2. 角色显式标记
    role_pats = [
        (r"权利人\s*[：:]\s*([\u4e00-\u9fff]{2,4})", "权利人"),
        (r"义务人\s*[：:]\s*([\u4e00-\u9fff]{2,4})", "义务人"),
        (r"抵押人\s*[：:]\s*([\u4e00-\u9fff]{2,4})", "权利人"),
        (r"被执行人\s*[：:]\s*([\u4e00-\u9fff]{2,4})", "被执行人"),
    ]
    for pat_str, role in role_pats:
        for m in re.finditer(pat_str, text):
            name = m.group(1)
            if is_valid_name(name) and name not in seen_names:
                seen_names.add(name)
                parties.append({
                    "role": role,
                    "name": name,
                    "number": "",
                    "delete_time": 0,
                })

    # 3. "XX名下"
    for m in re.finditer(r"([\u4e00-\u9fff]{2,4})名下", text):
        name = m.group(1)
        if is_valid_name(name) and name not in seen_names:
            seen_names.add(name)
            parties.append({
                "role": "权利人",
                "name": name,
                "number": "",
                "delete_time": 0,
            })

    # 4. 继承相关
    for m in re.finditer(r"([\u4e00-\u9fff]{2,4})去世", text):
        name = m.group(1)
        if is_valid_name(name) and name not in seen_names:
            seen_names.add(name)
            parties.append({
                "role": "被继承人",
                "name": name,
                "number": "",
                "delete_time": 0,
            })
    for m in re.finditer(r"([\u4e00-\u9fff]{2,4})继承", text):
        name = m.group(1)
        if is_valid_name(name) and name not in seen_names:
            seen_names.add(name)
            parties.append({
                "role": "继承人",
                "name": name,
                "number": "",
                "delete_time": 0,
            })

    return parties


def classify(title, text):
    combined = title + text[:300]
    if "继承" in combined:
        return "继承"
    if "遗失" in combined or "补发" in combined:
        return "遗失补发"
    if "执行" in combined:
        return "协助执行"
    if "注销" in combined:
        return "注销"
    if "抵押" in combined:
        return "抵押"
    if "首次" in combined:
        return "首次登记"
    return "其他"


def parse_document(doc):
    html_text = doc.get("html_text", "")
    if not html_text:
        return None

    soup = BeautifulSoup(html_text, "html.parser")
    text = clean_text(soup)

    if len(text) < 20:
        return None

    cert = parse_certificate_number(text)
    loc = parse_location(text)
    house = parse_house_type(text)
    parties = extract_parties(text)
    a_type = classify(doc.get("title", ""), text)

    if not cert and not loc and not parties:
        return None

    return {
        "certificate_number": cert,
        "real_estate_located": loc,
        "house_type": house,
        "parties": parties,
        "announcement_type": a_type,
    }


def main():
    client = pymongo.MongoClient(
        "mongodb://sdet:sdet2019`@172.18.255.7:27018/yuancheng"
    )
    col = client["yuancheng"]["zkszrzyhghj_bdcdj"]

    total = col.count_documents({})
    print(f"Total documents: {total}\n")

    results = []
    for i, doc in enumerate(col.find({})):
        parsed = parse_document(doc)
        if parsed:
            parsed["_id"] = str(doc["_id"])
            parsed["source_url"] = doc.get("url", "")
            parsed["title"] = doc.get("title", "")
            results.append(parsed)

        if (i + 1) % 500 == 0:
            print(f"  processed {i+1}/{total}...")

    # stats
    print(f"\n=== Results ===")
    print(f"Parsed records: {len(results)}")
    for key in ["certificate_number", "real_estate_located", "house_type", "parties"]:
        cnt = sum(1 for r in results if r.get(key))
        print(f"  {key}: {cnt}")

    types = {}
    for r in results:
        t = r.get("announcement_type", "other")
        types[t] = types.get(t, 0) + 1
    print(f"  announcement types: {types}")

    with open("parsed_real_estate.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\nSaved to parsed_real_estate.json")

    client.close()


if __name__ == "__main__":
    main()
