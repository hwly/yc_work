"""
福建省投资项目在线审批监管平台 - 滑动验证码自动识别与轨迹模拟
网站: https://fj.tzxm.gov.cn/eap/credit.searchMsg

trajectoryData 参数实现原理:
1. 从服务端获取验证码图片(image, gapImage, puzzleImage)、publicKey、imageToken、gapY
2. 通过图像对比找到缺口位置(gapX)
3. 模拟人类拖拽轨迹生成 dragPath
4. 构造 trajectoryData JSON 并用 RSA-2048 分段加密
5. POST 提交加密后的数据到验证接口

关键公式 (来自前端 JS updatePuzzlePosition):
  progress = (sliderValue - 20) / (trackRect.width - 30)
  puzzleX = progress * (380 - gapWidth - 20)  即 progress * 310
  所以 puzzleX 就是缺口在画布上的 X 坐标
"""

import requests
import json
import time
import random
import math
import base64
import io
import numpy as np
from datetime import datetime

try:
    from PIL import Image
except ImportError:
    print("pip install Pillow")
    exit(1)

try:
    from Crypto.PublicKey import RSA
    from Crypto.Cipher import PKCS1_v1_5
except ImportError:
    try:
        from Cryptodome.PublicKey import RSA
        from Cryptodome.Cipher import PKCS1_v1_5
    except ImportError:
        print("pip install pycryptodome")
        exit(1)


class FjTzxmCaptcha:
    BASE_URL = "https://fj.tzxm.gov.cn:443"
    CANVAS_WIDTH = 380
    GAP_WIDTH = 50
    GAP_HEIGHT = 80

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/131.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://fj.tzxm.gov.cn/eap/credit.searchMsg",
            "Origin": "https://fj.tzxm.gov.cn",
        })
        self.image_token = None
        self.public_key = None
        self.gap_y = None
        self.bg_array = None
        self.gap_array = None

    def get_slide_captcha(self):
        url = f"{self.BASE_URL}/eap/credit.vcodecheck?type=getSlideCaptcha"
        resp = self.session.post(url)
        data = resp.json()

        if not data.get("success"):
            raise Exception(f"获取验证码失败: {data.get('message', 'unknown')}")

        self.image_token = data["imageToken"]
        self.public_key = data["publicKey"]
        self.gap_y = data.get("gapY", 80)

        def decode_b64_img(b64_str):
            if "," in b64_str:
                b64_str = b64_str.split(",", 1)[1]
            padding = 4 - len(b64_str) % 4
            if padding != 4:
                b64_str += "=" * padding
            return np.array(Image.open(io.BytesIO(base64.b64decode(b64_str))))

        self.bg_array = decode_b64_img(data["image"])
        self.gap_array = decode_b64_img(data["gapImage"])

        print(f"[+] imageToken: {self.image_token[:30]}...")
        print(f"[+] bg shape: {self.bg_array.shape}, gap shape: {self.gap_array.shape}")
        return data

    def find_gap_position(self):
        """
        通过图像对比找到缺口X坐标
        原理: 缺口图在缺口位置有白色遮罩, 与原图差异最大
        使用 numpy 列向量求和 + 滑动窗口找到差异最大的区域
        """
        bg_gray = np.mean(self.bg_array[:, :, :3], axis=2)
        gap_gray = np.mean(self.gap_array[:, :, :3], axis=2)

        diff = np.abs(bg_gray - gap_gray)

        col_diff = np.sum(diff, axis=0)

        width = self.CANVAS_WIDTH
        window = self.GAP_WIDTH

        best_x = 0
        best_score = 0

        for x in range(30, width - window):
            score = np.sum(col_diff[x:x + window])
            if score > best_score:
                best_score = score
                best_x = x

        print(f"[+] gap detected at x={best_x}, score={int(best_score)}")
        return best_x

    @staticmethod
    def generate_random_string(length=16):
        chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        return "".join(random.choice(chars) for _ in range(length))

    def simulate_human_drag(self, gap_x):
        """
        模拟人类拖拽轨迹
        目标: 让 puzzleX = gap_x
        前端公式: puzzleX = progress * 310
        所以: progress = gap_x / 310
        """
        max_puzzle = self.CANVAS_WIDTH - self.GAP_WIDTH - 20  # 310
        progress_target = gap_x / max_puzzle

        slider_start = 20
        # 假设 slider track 宽度350, 对应前端 trackRect.width
        assumed_track = 350
        slider_end = slider_start + progress_target * (assumed_track - 30)
        total_distance = slider_end - slider_start

        drag_duration = random.randint(500, 1200)

        num_points = random.randint(25, 45)
        path = []
        start_time = int(time.time() * 1000) - drag_duration - random.randint(100, 500)

        for i in range(num_points):
            t = i / (num_points - 1)

            # ease-out cubic: 快速起步, 逐渐减速, 最后微调
            if t < 0.5:
                ease = 4 * t * t * t
            elif t < 0.85:
                ease = 0.5 + 0.45 * ((t - 0.5) / 0.35)
            else:
                dec = (t - 0.85) / 0.15
                ease = 0.95 + 0.05 * (1 - (1 - dec) ** 2)

            target_x = slider_start + total_distance * ease
            noise = random.uniform(-2.0, 2.0)
            if i == num_points - 1:
                noise = 0
                target_x = slider_end

            x = round(target_x + noise, 2)
            current_time = start_time + int(drag_duration * t)

            time_diff = current_time - (path[-1]["time"] if path else start_time)
            position_diff = abs(x - (path[-1]["x"] if path else slider_start))

            path.append({
                "x": x,
                "time": current_time,
                "timeDiff": time_diff,
                "positionDiff": round(position_diff, 2),
            })

        return path, drag_duration

    def encrypt_long(self, text, public_key_pem):
        """
        RSA-2048 分段加密 (对应前端 encryptLong)
        每245字节一段, 用 | 连接
        """
        if "BEGIN PUBLIC KEY" not in public_key_pem:
            public_key_pem = (
                "-----BEGIN PUBLIC KEY-----\n"
                + public_key_pem
                + "\n-----END PUBLIC KEY-----"
            )

        rsa_key = RSA.import_key(public_key_pem)
        cipher = PKCS1_v1_5.new(rsa_key)

        max_length = 245
        result = []
        for i in range(0, len(text), max_length):
            chunk = text[i:i + max_length]
            encrypted = cipher.encrypt(chunk.encode("utf-8"))
            result.append(base64.b64encode(encrypted).decode("utf-8"))

        return "|".join(result)

    def build_trajectory_data(self, drag_path, drag_duration, gap_x):
        """
        构造 trajectoryData 对象
        关键: puzzleX 就是缺口在画布上的X坐标
        前端公式: puzzleX = progress * (380 - 50 - 20) = progress * 310
        所以直接设 puzzleX = gap_x
        """
        trajectory = {
            "startX": drag_path[0]["x"],
            "endX": drag_path[-1]["x"],
            "dragDuration": drag_duration,
            "dragPath": drag_path,
            "puzzleX": gap_x,
            "gapX": 0,
            "imageToken": self.image_token,
            "timestamp": int(time.time() * 1000),
            "nonce": self.generate_random_string(16),
        }
        return trajectory

    def verify_captcha(self, encrypted_trajectory):
        url = (
            f"{self.BASE_URL}/eap/credit.vcodecheck"
            f"?type=slideValid&imageToken={self.image_token}"
        )
        resp = self.session.post(url, data={"trajectoryData": encrypted_trajectory})
        return resp.text

    def fetch_url(self, token):
        url = "https://fj.tzxm.gov.cn/eap/credit.showProjectInfo"
        data = {
            "page": "",
            "project_name": "",
            "project_code": "",
            "front_time": "",
            "behind_time": "",
            "project_type": "",
            "AreaName": "",
            "AreaCode": "",
            "is_in": "",
            "enterprise_name": "",
            "captchaToken": token
        }
        response = self.session.post(url, data=data)
        print(response.text)


    def run(self, max_retries=3):
        print("=" * 60)
        print("FJ TZXM - Slide Captcha Automation")
        print("=" * 60)

        for attempt in range(1, max_retries + 1):
            print(f"\n--- Attempt {attempt}/{max_retries} ---")

            try:
                print("\n[1] getSlideCaptcha...")
                self.get_slide_captcha()

                print("\n[2] detect gap position...")
                gap_x = self.find_gap_position()

                print("\n[3] simulate drag trajectory...")
                drag_path, drag_duration = self.simulate_human_drag(gap_x)
                print(f"    points: {len(drag_path)}, duration: {drag_duration}ms")

                print("\n[4] build & encrypt trajectoryData...")
                trajectory = self.build_trajectory_data(drag_path, drag_duration, gap_x)
                trajectory_json = json.dumps(trajectory, ensure_ascii=False)
                print(f"    json length: {len(trajectory_json)}")

                encrypted = self.encrypt_long(trajectory_json, self.public_key)
                print(f"    encrypted length: {len(encrypted)}, segments: {encrypted.count('|') + 1}")

                print("\n[5] submit verification...")
                result = self.verify_captcha(encrypted)
                print(f"    response: {result}")

                try:
                    result_data = json.loads(result)
                    if result_data.get("success"):
                        token = result_data.get("token", "")
                        print(f"\n[OK] SUCCESS! token: {token[:40]}...")
                        return token
                    else:
                        msg = result_data.get("message", "unknown")
                        print(f"\n[FAIL] {msg}")
                except json.JSONDecodeError:
                    print(f"\n[FAIL] non-JSON response: {result[:200]}")

            except Exception as e:
                print(f"\n[ERROR] {e}")

            if attempt < max_retries:
                wait = random.uniform(1, 3)
                print(f"\n    retrying in {wait:.1f}s...")
                time.sleep(wait)

        return None


if __name__ == "__main__":
    captcha = FjTzxmCaptcha()
    captcha.run()
