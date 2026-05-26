import requests
import json
import time
import random
import base64
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5


class FJZXM_Crawler:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Referer': 'https://fj.tzxm.gov.cn/eap/credit.searchMsg'
        }
        self.session.headers.update(self.headers)
        self.captcha_state = {}

    def get_captcha(self):
        """获取验证码图片和公钥"""
        url = "https://fj.tzxm.gov.cn:443/eap/credit.vcodecheck"
        params = {'type': 'getSlideCaptcha'}

        response = self.session.post(url, params=params)
        data = response.json()

        if data.get('success'):
            self.captcha_state['imageToken'] = data.get('imageToken')
            self.captcha_state['publicKey'] = data.get('publicKey')
            self.captcha_state['gapY'] = data.get('gapY')

            # 保存图片（可选）
            # with open('background.png', 'wb') as f:
            #     f.write(base64.b64decode(data.get('image').split(',')[1]))
            # with open('puzzle.png', 'wb') as f:
            #     f.write(base64.b64decode(data.get('puzzleImage').split(',')[1]))
            # with open('gap.png', 'wb') as f:
            #     f.write(base64.b64decode(data.get('gapImage').split(',')[1]))

            print(f"获取验证码成功，imageToken: {self.captcha_state['imageToken']}")
            return True
        else:
            print(f"获取验证码失败: {data.get('message')}")
            return False

    def generate_trajectory(self, start_x, end_x, duration=1500):
        """生成滑动轨迹"""
        trajectory = []
        current_time = int(time.time() * 1000)
        start_time = current_time

        # 生成随机轨迹点
        steps = random.randint(15, 30)
        step_x = (end_x - start_x) / steps
        step_time = duration / steps

        for i in range(steps):
            x = start_x + step_x * i
            # 添加一些随机波动
            x += random.uniform(-2, 2)
            t = start_time + int(step_time * i)

            if i == 0:
                time_diff = 0
                position_diff = 0
            else:
                time_diff = int(step_time)
                position_diff = abs(trajectory[-1]['x'] - x)

            trajectory.append({
                'x': x,
                'time': t,
                'timeDiff': time_diff,
                'positionDiff': position_diff
            })

        # 最后一个点
        trajectory.append({
            'x': end_x,
            'time': start_time + duration,
            'timeDiff': int(step_time),
            'positionDiff': abs(trajectory[-1]['x'] - end_x)
        })

        return trajectory

    def encrypt_trajectory(self, trajectory_data):
        """RSA分段加密轨迹数据"""
        public_key = self.captcha_state['publicKey']
        json_data = json.dumps(trajectory_data)

        # 导入公钥
        der_data = base64.b64decode(public_key)
        rsa_key = RSA.import_key(der_data)
        # rsa_key = RSA.import_key(public_key)
        cipher = PKCS1_v1_5.new(rsa_key)

        max_length = 245  # RSA-2048 with PKCS1Padding
        encrypted_chunks = []

        for i in range(0, len(json_data), max_length):
            chunk = json_data[i:i + max_length]
            encrypted_chunk = cipher.encrypt(chunk.encode('utf-8'))
            encrypted_chunks.append(base64.b64encode(encrypted_chunk).decode('utf-8'))

        return '|'.join(encrypted_chunks)

    def verify_captcha(self, gap_x=280):
        """验证滑动验证码"""
        # 生成轨迹
        start_x = 20
        end_x = start_x + gap_x  # 假设缺口在280位置（需要根据实际情况调整）
        drag_duration = random.randint(1000, 2000)
        drag_path = self.generate_trajectory(start_x, end_x, drag_duration)

        # 计算puzzleX
        track_width = 300  # 滑块轨道宽度（需要根据实际情况调整）
        progress = (end_x - 20) / (track_width - 30)
        puzzle_x = progress * (380 - 50 - 20)  # 380是画布宽度，50是缺口宽度

        # 构造轨迹数据
        trajectory_data = {
            'startX': drag_path[0]['x'],
            'endX': drag_path[-1]['x'],
            'dragDuration': drag_duration,
            'dragPath': drag_path,
            'puzzleX': puzzle_x,
            'gapX': gap_x,
            'imageToken': self.captcha_state['imageToken'],
            'timestamp': int(time.time() * 1000),
            'nonce': ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789', k=16))
        }

        # 加密
        encrypted = self.encrypt_trajectory(trajectory_data)

        # 提交验证
        url = f"https://fj.tzxm.gov.cn:443/eap/credit.vcodecheck?type=slideValid&imageToken={self.captcha_state['imageToken']}"
        data = {'trajectoryData': encrypted}

        response = self.session.post(url, data=data)
        result = response.json()

        if result.get('success'):
            self.captcha_state['token'] = result.get('token')
            self.captcha_state['remainingAttempts'] = result.get('remainingAttempts')
            self.captcha_state['expiryTime'] = result.get('expiryTime')
            print(f"验证成功，token: {self.captcha_state['token']}")
            return True
        else:
            print(f"验证失败: {result.get('message')}")
            return False

    def search_project(self, project_code):
        """查询项目信息"""
        # 先获取并验证验证码
        if not self.get_captcha():
            return None

        if not self.verify_captcha():
            return None

        # 构造查询参数
        url = "https://fj.tzxm.gov.cn:443/eap/credit.showProjectInfo"
        data = {
            'projectCode': project_code,
            'captchaToken': self.captcha_state['token'],
            'page': '1'
        }

        response = self.session.post(url, data=data)

        # 保存响应（可选）
        with open('search_result.html', 'w', encoding='utf-8') as f:
            f.write(response.text)

        print(f"查询完成，响应已保存到 search_result.html")
        return response.text


if __name__ == "__main__":
    crawler = FJZXM_Crawler()

    # 示例：查询项目
    project_code = input("请输入项目代码: ")
    crawler.search_project(project_code)
