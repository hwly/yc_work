from PIL import Image
import numpy as np

# 拼豆常用颜色映射（RGB值到拼豆颜色名称）
PERLER_COLORS = {
    (255, 255, 255): '白色',
    (0, 0, 0): '黑色',
    (255, 0, 0): '红色',
    (0, 0, 255): '蓝色',
    (0, 255, 0): '绿色',
    (255, 255, 0): '黄色',
    (255, 165, 0): '橙色',
    (128, 0, 128): '紫色',
    (255, 192, 203): '粉色',
    (165, 42, 42): '棕色',
    (192, 192, 192): '灰色',
    (0, 255, 255): '青色',
    (255, 0, 255): '洋红色'
}

def closest_color(rgb):
    """
    找到最接近的拼豆颜色
    """
    min_distance = float('inf')
    closest = None
    for color in PERLER_COLORS:
        distance = sum((a - b) ** 2 for a, b in zip(rgb, color))
        if distance < min_distance:
            min_distance = distance
            closest = color
    return closest

def generate_perler_pattern(image_path, size=(20, 20)):
    """
    生成拼豆点位图
    
    Args:
        image_path: 图像路径
        size: 拼豆图案的尺寸 (宽度, 高度)
    
    Returns:
        拼豆点位图数据和颜色映射
    """
    # 打开并调整图像大小
    img = Image.open(image_path)
    img = img.resize(size, Image.LANCZOS)
    img = img.convert('RGB')
    
    # 处理图像数据
    width, height = img.size
    pattern = []
    color_map = {}
    color_index = 1
    
    for y in range(height):
        row = []
        for x in range(width):
            rgb = img.getpixel((x, y))
            closest = closest_color(rgb)
            color_name = PERLER_COLORS[closest]
            
            if color_name not in color_map:
                color_map[color_name] = color_index
                color_index += 1
            
            row.append(color_map[color_name])
        pattern.append(row)
    
    return pattern, color_map

def print_perler_pattern(pattern, color_map):
    """
    打印拼豆点位图
    """
    print("拼豆点位图：")
    print(f"尺寸: {len(pattern[0])} x {len(pattern)}")
    print()
    
    # 打印颜色映射
    print("颜色映射：")
    for color, index in color_map.items():
        print(f"{index}: {color}")
    print()
    
    # 打印点位图
    print("点位图：")
    for row in pattern:
        line = ' '.join(str(cell) for cell in row)
        print(line)

def save_perler_pattern(pattern, color_map, output_file):
    """
    保存拼豆点位图到文件
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("拼豆点位图\n")
        f.write(f"尺寸: {len(pattern[0])} x {len(pattern)}\n\n")
        
        f.write("颜色映射：\n")
        for color, index in color_map.items():
            f.write(f"{index}: {color}\n")
        f.write("\n")
        
        f.write("点位图：\n")
        for row in pattern:
            line = ' '.join(str(cell) for cell in row)
            f.write(line + "\n")

def main():
    # 替换为你的图像路径
    image_path = "c:\\Users\\YC\\Desktop\\test_bag(1)\\test.jpg"
    output_file = "c:\\Users\\YC\\Desktop\\test_bag(1)\\perler_pattern.txt"
    
    # 生成拼豆图案
    pattern, color_map = generate_perler_pattern(image_path, size=(30, 30))
    
    # 打印结果
    print_perler_pattern(pattern, color_map)
    
    # 保存结果
    save_perler_pattern(pattern, color_map, output_file)
    print(f"\n图案已保存到: {output_file}")

if __name__ == "__main__":
    main()
