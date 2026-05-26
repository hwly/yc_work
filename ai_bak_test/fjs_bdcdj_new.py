import requests
import json
import time
import random
import math
import base64
import re
import os
from io import BytesIO

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5


BASE_URL = "https://fj.tzxm.gov.cn:443"
CANVAS_WIDTH = 380
GAP_WIDTH = 50
GAP_HEIGHT = 80
SLIDER_INIT = 20
TRACK_WIDTH = 300


def generate_timestamp():
    ts = str(int(time.time() * 1000))
    first_12 = ts[:12]
    check = sum(int(d) for d in first_12) % 10
    return first_12 + str(check)


def generate_random_string(length=16):
    chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    return ''.join(random.choice(chars) for _ in range(length))


def rsa_encrypt_long(text, public_key_pem):
    der_data = base64.b64decode(public_key_pem)

    rsa_key = RSA.import_key(der_data)
    cipher = PKCS1_v1_5.new(rsa_key)
    max_len = 245
    chunks = []
    for i in range(0, len(text), max_len):
        chunk = text[i:i + max_len]
        encrypted = cipher.encrypt(chunk.encode('utf-8'))
        chunks.append(base64.b64encode(encrypted).decode('utf-8'))
    return '|'.join(chunks)


def find_gap_position(background_b64, gap_b64):
    if not HAS_PIL:
        print("[WARN] PIL not installed, cannot detect gap. Using default offset.")
        return random.randint(150, 280)
    bg_data = background_b64
    if ',' in bg_data:
        bg_data = bg_data.split(',', 1)[1]
    gap_data = gap_b64
    if ',' in gap_data:
        gap_data = gap_data.split(',', 1)[1]
    bg_img = Image.open(BytesIO(base64.b64decode(bg_data))).convert('RGBA')
    gap_img = Image.open(BytesIO(base64.b64decode(gap_data))).convert('RGBA')
    bg_pixels = bg_img.load()
    gap_pixels = gap_img.load()
    w, h = bg_img.size
    min_diff = float('inf')
    best_x = 0
    step = 2
    for x in range(0, w - GAP_WIDTH, step):
        diff = 0
        count = 0
        for gx in range(0, GAP_WIDTH, 4):
            for gy in range(0, GAP_HEIGHT, 4):
                try:
                    bp = bg_pixels[x + gx, gy]
                    gp = gap_pixels[gx, gy]
                    if gp[3] > 200:
                        diff += abs(bp[0] - gp[0]) + abs(bp[1] - gp[1]) + abs(bp[2] - gp[2])
                        count += 1
                except IndexError:
                    pass
        if count > 0:
            avg_diff = diff / count
        else:
            avg_diff = float('inf')
        if avg_diff < min_diff:
            min_diff = avg_diff
            best_x = x
    return best_x


def generate_human_trajectory(start_x, end_x, duration=None):
    if duration is None:
        distance = abs(end_x - start_x)
        duration = int(distance * random.uniform(3.0, 5.5))
        duration = max(600, min(duration, 2500))
    trajectory = []
    current_time = int(time.time() * 1000)
    drag_start_time = current_time
    distance = end_x - start_x
    total_steps = random.randint(20, 40)
    t = 0
    last_x = start_x
    for i in range(total_steps + 1):
        progress = i / total_steps
        if progress < 0.3:
            ease = 2.5 * progress * progress
        elif progress < 0.7:
            ease = 0.3 + 1.4 * (progress - 0.3)
        else:
            remaining = 1.0 - progress
            ease = 1.0 - 2.5 * remaining * remaining
        x = start_x + distance * ease
        noise = random.gauss(0, 1.2)
        x += noise
        if i == total_steps:
            x = end_x
        current_time += int(duration / total_steps) + random.randint(-5, 5)
        position_diff = abs(x - last_x)
        if i == 0:
            time_diff = 0
            position_diff = 0
        else:
            time_diff = current_time - (trajectory[-1]['time'] if trajectory else drag_start_time)
        if position_diff > 2 or len(trajectory) == 0:
            trajectory.append({
                'x': round(x, 2),
                'time': current_time,
                'timeDiff': time_diff,
                'positionDiff': round(position_diff, 2)
            })
            last_x = x
    return trajectory, duration


class FJZXM_Crawler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Referer': BASE_URL + '/eap/credit.searchMsg',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self.captcha_token = None
        self.remaining_attempts = 0
        self.expiry_time = None

    def init_session(self):
        url = BASE_URL + "/eap/credit.searchMsg"
        resp = self.session.get(url)
        print(f"[INIT] 访问主页: {resp.status_code}")
        return resp.status_code == 200

    def get_captcha(self):
        url = BASE_URL + "/eap/credit.vcodecheck"
        params = {'type': 'getSlideCaptcha'}
        resp = self.session.post(url, params=params)
        data = resp.json()
        if data.get('success'):
            image_token = data.get('imageToken')
            public_key = data.get('publicKey')
            gap_y = data.get('gapY')
            background_img = data.get('image')
            gap_img = data.get('gapImage')
            puzzle_img = data.get('puzzleImage')
            print(f"[CAPTCHA] 获取成功 imageToken={image_token}")
            return {
                'imageToken': image_token,
                'publicKey': public_key,
                'gapY': gap_y,
                'backgroundImage': background_img,
                'gapImage': gap_img,
                'puzzleImage': puzzle_img,
            }
        else:
            print(f"[CAPTCHA] 获取失败: {data.get('message')}")
            return None

    def solve_captcha(self, captcha_info):
        gap_x = find_gap_position(
            captcha_info['backgroundImage'],
            captcha_info['gapImage']
        )
        print(f"[SOLVE] 检测到缺口位置 gapX={gap_x}")
        progress = (gap_x - SLIDER_INIT) / (TRACK_WIDTH - 30)
        puzzle_x = progress * (CANVAS_WIDTH - GAP_WIDTH - 20)
        start_x = SLIDER_INIT
        end_x = SLIDER_INIT + gap_x
        drag_path, drag_duration = generate_human_trajectory(start_x, end_x)
        trajectory_data = {
            'startX': drag_path[0]['x'],
            'endX': drag_path[-1]['x'],
            'dragDuration': drag_duration,
            'dragPath': drag_path,
            'puzzleX': round(puzzle_x, 2),
            'gapX': gap_x,
            'imageToken': captcha_info['imageToken'],
            'timestamp': int(time.time() * 1000),
            'nonce': generate_random_string(16)
        }
        encrypted = rsa_encrypt_long(
            json.dumps(trajectory_data),
            captcha_info['publicKey']
        )
        url = BASE_URL + "/eap/credit.vcodecheck"
        params = {
            'type': 'slideValid',
            'imageToken': captcha_info['imageToken']
        }
        resp = self.session.post(url, params=params, data={'trajectoryData': encrypted})
        result = resp.json()
        if result.get('success'):
            self.captcha_token = result.get('token')
            self.remaining_attempts = result.get('remainingAttempts', 0)
            self.expiry_time = result.get('expiryTime')
            print(f"[SOLVE] 验证成功! token={self.captcha_token}, 剩余免验次数={self.remaining_attempts}")
            return True
        else:
            msg = result.get('message', '未知错误')
            print(f"[SOLVE] 验证失败: {msg}")
            return False

    def search(self, project_name='', project_code='', front_time='',
               behind_time='', project_type='', area_name='', area_code='',
               is_in='', enterprise_name='', page=1, max_retries=5):
        for attempt in range(1, max_retries + 1):
            print(f"\n[SEARCH] 第 {attempt} 次尝试...")
            captcha_info = self.get_captcha()
            if not captcha_info:
                print("[SEARCH] 获取验证码失败，重试...")
                time.sleep(random.uniform(1, 2))
                continue
            if not self.solve_captcha(captcha_info):
                print("[SEARCH] 验证码验证失败，重试...")
                time.sleep(random.uniform(1, 2))
                continue
            form_data = {
                'page': str(page),
                'project_name': project_name,
                'project_code': project_code,
                'front_time': front_time,
                'behind_time': behind_time,
                'project_type': project_type,
                'AreaName': area_name,
                'AreaCode': area_code,
                'is_in': is_in,
                'enterprise_name': enterprise_name,
                'captchaToken': self.captcha_token,
            }
            url = BASE_URL + "/eap/credit.showProjectInfo"
            ts = generate_timestamp()
            url_with_ts = url + "?timestamp=" + ts
            resp = self.session.post(url_with_ts, data=form_data)
            print(f"[SEARCH] 查询响应状态: {resp.status_code}, 长度: {len(resp.text)}")
            if resp.status_code == 200 and len(resp.text) > 1000:
                return resp.text
            else:
                print("[SEARCH] 查询结果异常，重试...")
                time.sleep(random.uniform(1, 2))
        print(f"[SEARCH] 已达最大重试次数 {max_retries}，放弃")
        return None

    def parse_results(self, html):
        results = []
        pattern = r'applyproject\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']\s*\)'
        matches = re.findall(pattern, html)
        for code, biaoji in matches:
            results.append({
                'projectcode': code,
                'biaoji': biaoji,
            })
        total_pattern = r'共\s*(\d+)\s*条'
        total_match = re.search(total_pattern, html)
        total = int(total_match.group(1)) if total_match else 0
        page_pattern = r'共\s*(\d+)\s*页'
        page_match = re.search(page_pattern, html)
        total_pages = int(page_match.group(1)) if page_match else 0
        return {
            'total': total,
            'total_pages': total_pages,
            'items': results,
        }

    def get_project_detail(self, project_code, biaoji):
        url = BASE_URL + "/eap/credit.publicShow"
        params = {
            'projectcode': project_code,
            'biaoji': biaoji,
        }
        resp = self.session.get(url, params=params)
        print(f"[DETAIL] 项目详情状态: {resp.status_code}")
        return resp.text


def main():
    crawler = FJZXM_Crawler()
    print("=" * 60)
    print("福建省投资项目在线审批监管平台 - 项目查询爬虫")
    print("=" * 60)
    if not crawler.init_session():
        print("[ERROR] 初始化会话失败")
        return
    print("\n请选择查询方式:")
    print("1. 按项目名称查询")
    print("2. 按项目代码查询")
    print("3. 按企业名称查询")
    print("4. 综合查询（输入所有条件）")
    choice = input("\n请输入选项 (1-4): ").strip()
    kwargs = {}
    if choice == '1':
        kwargs['project_name'] = input("请输入项目名称: ").strip()
    elif choice == '2':
        kwargs['project_code'] = input("请输入项目代码: ").strip()
    elif choice == '3':
        kwargs['enterprise_name'] = input("请输入企业名称: ").strip()
    elif choice == '4':
        kwargs['project_name'] = input("项目名称 (留空跳过): ").strip()
        kwargs['project_code'] = input("项目代码 (留空跳过): ").strip()
        kwargs['enterprise_name'] = input("企业名称 (留空跳过): ").strip()
        kwargs['front_time'] = input("开始日期 如 2024-01-01 (留空跳过): ").strip()
        kwargs['behind_time'] = input("结束日期 如 2024-12-31 (留空跳过): ").strip()
        print("项目类型: A00001=基本建设, A00002=技术改造, A00003=房地产开发")
        kwargs['project_type'] = input("项目类型代码 (留空跳过): ").strip()
        kwargs['is_in'] = input("是否入库: 0=否, 1=是 (留空跳过): ").strip()
    else:
        print("无效选项")
        return
    page = 1
    all_results = []
    while True:
        kwargs['page'] = page
        print(f"\n{'=' * 40}")
        print(f"正在查询第 {page} 页...")
        html = crawler.search(**kwargs)
        if not html:
            print("[ERROR] 查询失败")
            break
        parsed = crawler.parse_results(html)
        print(f"\n查询结果: 共 {parsed['total']} 条, 共 {parsed['total_pages']} 页")
        if parsed['items']:
            print(f"第 {page} 页找到 {len(parsed['items'])} 个项目:")
            for i, item in enumerate(parsed['items'], 1):
                print(f"  {i}. 项目代码: {item['projectcode']} (标记: {item['biaoji']})")
            all_results.extend(parsed['items'])
        else:
            print("本页无结果")
        if page >= parsed['total_pages'] or parsed['total_pages'] == 0:
            print("\n已到最后一页")
            break
        next_page = input(f"\n当前第{page}页, 共{parsed['total_pages']}页。输入n下一页, q退出, 或页码跳转: ").strip().lower()
        if next_page == 'q':
            break
        elif next_page == 'n' or next_page == '':
            page += 1
        else:
            try:
                page = int(next_page)
            except ValueError:
                page += 1
        time.sleep(random.uniform(0.5, 1.5))
    output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'search_results.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存到 {output_file}")
    print(f"共获取 {len(all_results)} 个项目")


if __name__ == '__main__':
    main()
