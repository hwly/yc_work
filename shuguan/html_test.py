import cv2
import numpy as np
import ddddocr
from PIL import Image
import io
import os
import re


def enhance_captcha(image_path, debug=False):
    """
    使用OpenCV优化验证码清晰度
    :param image_path: 验证码图片路径
    :param debug: 是否显示处理过程
    :return: 处理后的图像字节流
    """
    # 读取图像
    img = cv2.imread(image_path)
    if img is None:
        # 备用读取方式
        with open(image_path, 'rb') as f:
            img_array = np.frombuffer(f.read(), dtype=np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

    img = remove_complex_background(img)
    # 1. 超分辨率增强（低分辨率图像）
    if min(img.shape[:2]) < 80:
        img = super_resolution(img, scale=2)

    # 2. 颜色空间优化
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    # 增强亮度通道
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced_l = clahe.apply(l)

    # 合并通道并转换回BGR
    enhanced_lab = cv2.merge([enhanced_l, a, b])
    img = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

    # 3. 背景去除
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # 4. 降噪处理
    denoised = cv2.fastNlMeansDenoising(thresh, h=10, templateWindowSize=7, searchWindowSize=21)

    # 5. 形态学优化
    # 估计笔画宽度
    dist_transform = cv2.distanceTransform(denoised, cv2.DIST_L2, 5)
    stroke_width = np.percentile(dist_transform[dist_transform > 0], 90)
    kernel_size = max(1, int(stroke_width * 0.7))

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    closed = cv2.morphologyEx(denoised, cv2.MORPH_CLOSE, kernel)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel)

    # 6. 锐化处理
    sharpen_kernel = np.array([[0, -1, 0],
                               [-1, 5, -1],
                               [0, -1, 0]])
    sharpened = cv2.filter2D(opened, -1, sharpen_kernel)

    # 7. 去除干扰线
    horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 1))
    horizontal = cv2.morphologyEx(sharpened, cv2.MORPH_OPEN, horizontal_kernel)

    vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 15))
    vertical = cv2.morphologyEx(sharpened, cv2.MORPH_OPEN, vertical_kernel)

    lines_removed = sharpened - horizontal - vertical

    # 最终清理
    result = cv2.medianBlur(lines_removed, 3)

    # 转换为PIL图像格式（ddddocr所需）
    pil_img = Image.fromarray(result)

    # 调试显示
    if debug:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(15, 10))

        # 原始图像
        plt.subplot(231)
        plt.imshow(cv2.cvtColor(cv2.imread(image_path), cv2.COLOR_BGR2RGB))
        plt.title('原始验证码')
        plt.axis('off')

        # 灰度图
        plt.subplot(232)
        plt.imshow(gray, cmap='gray')
        plt.title('灰度图')
        plt.axis('off')

        # 二值化
        plt.subplot(233)
        plt.imshow(thresh, cmap='gray')
        plt.title('二值化')
        plt.axis('off')

        # 降噪后
        plt.subplot(234)
        plt.imshow(denoised, cmap='gray')
        plt.title('降噪后')
        plt.axis('off')

        # 形态学处理
        plt.subplot(235)
        plt.imshow(opened, cmap='gray')
        plt.title('形态学优化')
        plt.axis('off')

        # 最终结果
        plt.subplot(236)
        plt.imshow(result, cmap='gray')
        plt.title('最终结果')
        plt.axis('off')

        plt.tight_layout()
        plt.show()

    # 转换为字节流
    img_byte_arr = io.BytesIO()
    pil_img.save(img_byte_arr, format='PNG')
    return img_byte_arr.getvalue()


def super_resolution(img, scale=2):
    """超分辨率增强函数"""
    try:
        # 使用OpenCV的dnn_superres模块
        sr = cv2.dnn_superres.DnnSuperResImpl_create()

        # 根据放大倍数选择模型
        if scale == 2:
            model_name = "FSRCNN_x2.pb"
            model_type = "fsrcnn"
        elif scale == 3:
            model_name = "FSRCNN_x3.pb"
            model_type = "fsrcnn"
        else:  # scale=4
            model_name = "EDSR_x4.pb"
            model_type = "edsr"

        # 检查模型文件是否存在
        if not os.path.exists(model_name):
            # 如果模型文件不存在，使用传统方法
            raise FileNotFoundError(f"模型文件 {model_name} 不存在")

        # 读取模型
        sr.readModel(model_name)
        sr.setModel(model_type, scale)

        # 应用超分辨率
        return sr.upsample(img)

    except Exception as e:
        print(f"超分辨率失败，使用传统方法: {str(e)}")
        # 传统插值方法
        height, width = img.shape[:2]
        return cv2.resize(img, (width * scale, height * scale),
                          interpolation=cv2.INTER_CUBIC)


def recognize_with_ddddocr(image_bytes, char_set=None):
    """
    使用ddddocr识别验证码
    :param image_bytes: 图像字节流
    :param char_set: 自定义字符集（可选）
    :return: 识别结果
    """
    # 初始化ddddocr
    ocr = ddddocr.DdddOcr(
        show_ad=False,  # 不显示广告
    )

    # 识别验证码
    try:
        result = ocr.classification(image_bytes)
        return result
    except Exception as e:
        print(f"ddddocr识别失败: {str(e)}")
        return None


def post_process_result(result, expected_length=4):
    """
    对识别结果进行后处理
    :param result: 原始识别结果
    :param expected_length: 预期验证码长度
    :return: 处理后的结果
    """
    if not result:
        return ""

    # 1. 移除非字母数字字符
    cleaned = re.sub(r'[^a-zA-Z0-9]', '', result)

    # 2. 常见字符替换
    replacements = {
        '0': 'O',  # 数字0和大写O
        '1': 'I',  # 数字1和大写I
        '2': 'Z',
        '5': 'S',
        '8': 'B',
        'l': '1',  # 小写L和数字1
        'i': '1',  # 小写i和数字1
        'o': '0',  # 小写o和数字0
        's': '5'
    }

    for wrong, correct in replacements.items():
        cleaned = cleaned.replace(wrong, correct)

    # 3. 长度校正
    if len(cleaned) < expected_length:
        # 尝试填充常见字符
        cleaned = cleaned.ljust(expected_length, '0')[:expected_length]
    elif len(cleaned) > expected_length:
        # 截断过长的结果
        cleaned = cleaned[:expected_length]

    # 4. 转换为大写（如果验证码通常是大写）
    return cleaned.upper()


def remove_complex_background(img):
    """去除复杂背景"""
    # 转换到HSV空间
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 计算颜色直方图
    hist = cv2.calcHist([hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])

    # 找到背景主色调
    max_val = np.max(hist)
    loc = np.where(hist == max_val)
    h_val, s_val = loc[0][0], loc[1][0]

    # 创建背景掩码
    lower_bg = np.array([max(0, h_val - 10), max(0, s_val - 40), 0])
    upper_bg = np.array([min(179, h_val + 10), min(255, s_val + 40), 255])
    mask = cv2.inRange(hsv, lower_bg, upper_bg)

    # 反转掩码得到前景
    foreground = cv2.bitwise_and(img, img, mask=~mask)

    # 填充背景为白色
    result = np.full_like(img, 255)
    result = cv2.bitwise_and(result, result, mask=mask)
    result += foreground

    return result


def recognize_captcha(image_path, char_set=None, expected_length=4, debug=False):
    """
    完整验证码识别流程
    :param image_path: 验证码图片路径
    :param char_set: 自定义字符集（可选）
    :param expected_length: 预期验证码长度
    :param debug: 是否显示处理过程
    :return: 识别结果
    """
    # 1. 图像预处理
    processed_image = enhance_captcha(image_path, debug=debug)

    # 2. 使用ddddocr识别
    raw_result = recognize_with_ddddocr(processed_image, char_set)

    # 3. 结果后处理
    final_result = post_process_result(raw_result, expected_length)

    return final_result


# 使用示例
if __name__ == "__main__":
    # 示例验证码路径
    captcha_path = r"C:\Users\YC\Desktop\security_.jpg"

    # 自定义字符集（根据验证码内容调整）
    # 示例：只包含数字和大写字母
    custom_char_set = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # 执行识别
    result = recognize_captcha(
        captcha_path,
        char_set=custom_char_set,
        expected_length=5,  # 假设验证码长度为5
        debug=True  # 显示处理过程
    )

    print(f"原始验证码: {captcha_path}")
    print(f"识别结果: {result}")

    # 保存处理后的图像
    processed_image = enhance_captcha(captcha_path)
    with open("processed_captcha.png", "wb") as f:
        f.write(processed_image)
    print("已保存处理后的图像: processed_captcha.png")