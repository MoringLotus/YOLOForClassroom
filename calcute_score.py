import json
import math
from predict_score import get_score
def calculate_and_save_average(file_path, output_file):
    model_path = "/amax/2020/hx2024/labtask/yolov10/useful/classroom_score_model.pth"
    score = get_score(model_path, file_path)

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        # 2. 添加新字段（如果字段已存在会被覆盖)
        while score >= 100:
            score = score - 5.5
        data['overall_evaluation'] = score 



        # 3. 写回原文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)  
    
    # return score
    
#     print(f"结果已保存到 {output_file}") 
# def calculate_and_save_average(file_path, output_file="average_concentration.txt"):
    
#     # 1. 读取JSON文件
#     with open(file_path, 'r', encoding='utf-8') as f:
#         data = json.load(f)
    
#     # 2. 提取所有课堂专注度
#     concentration_scores = [item["课堂专注度"] for item in data]
    
#     # 3. 计算平均分（保留2位小数）
#     average = sum(concentration_scores) / len(concentration_scores)
    
#     average = math.sqrt(average) * 10
#     # 4. 将结果保存到txt文件
#     with open(output_file, 'w', encoding='utf-8') as f:
#         f.write(f"课堂评分: {average:.2f}")
    
#     print(f"结果已保存到 {output_file}")

# 使用示例
# input_file = "/amax/2020/hx2024/labtask/yolov10/useful/test_output/stream0-大脑的奥秘_付悦1-20211129162208_20211129171628_3259/backend_file/backend.json"  # 替换为你的JSON文件路径
# calculate_and_save_average(input_file)