# 文件名: scorer.py
# 功能: 提供一个独立的函数，用于加载预训练模型并对单个JSON文件进行评分。

import torch
import torch.nn as nn
import numpy as np
import json
import os

# ==============================================================================
# 依赖组件: 模型定义和特征提取器
# 这些必须与训练时使用的版本完全一致。
# ==============================================================================

class WeightedAverageNet(nn.Module):
    """模型类的定义。"""
    def __init__(self, num_features):
        super(WeightedAverageNet, self).__init__()
        self.linear = nn.Linear(num_features, 1)

    def forward(self, x):
        return self.linear(x)

def feature_extractor(data):
    """特征提取函数。"""
    features = []
    tm = data['teaching_metrics']
    lm = data['learning_metrics']
    
    features.append(np.mean(tm['qa_frequency']['y_axis']))
    features.append(np.mean(tm['class_interaction_frequency']['y_axis']))
    features.append(np.mean(lm['head_up_rate']['y_axis']))
    features.append(np.mean(lm['class_concentration']['y_axis']))
    features.append(np.mean(lm['interaction_prompts']['y_axis']))
    
    features.extend(tm['teaching_resource_usage']['y_axis'])
    features.extend(tm['teaching_behavior_distribution']['y_axis'])
    
    return torch.tensor(features, dtype=torch.float32)


# ==============================================================================
# 核心评分函数 (已封装)
# ==============================================================================

def get_score(model_path: str, json_path: str) -> float:
    """
    加载模型并对指定的单个JSON文件进行预测，返回分数。

    Args:
        model_path (str): 已保存的模型权重文件路径 (.pth)。
        json_path (str): 需要评分的JSON文件路径。

    Returns:
        float: 预测的分数。

    Raises:
        FileNotFoundError: 如果模型文件或JSON文件未找到。
        ValueError: 如果JSON文件内容不正确（如缺少关键字段）。
        Exception: 其他未知错误。
    """
    # --- 1. 验证输入文件是否存在 ---
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"模型文件未找到 -> {model_path}")
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"JSON文件未找到 -> {json_path}")

    try:
        # --- 2. 加载模型 ---
        # 使用 map_location=torch.device('cpu') 确保即使在没有GPU的机器上也能运行
        checkpoint = torch.load(model_path, map_location=torch.device('cpu'))
        num_features = checkpoint['num_features']
        
        model = WeightedAverageNet(num_features)
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()  # 设置为评估模式

        # --- 3. 加载并处理JSON数据 ---
        with open(json_path, 'r', encoding='utf-8') as f:
            data_sample = json.load(f)
        
        feature_vector = feature_extractor(data_sample)
        
        # --- 4. 进行预测 ---
        with torch.no_grad(): # 推理时禁用梯度计算
            # 模型需要一个批次维度, 所以用 unsqueeze(0) 将 [N] 变为 [1, N]
            feature_tensor = feature_vector.unsqueeze(0)
            predicted_score = model(feature_tensor)
        
        # 返回纯净的浮点数结果
        return predicted_score.item()

    except KeyError as e:
        # 如果JSON缺少字段，这是一个数据格式错误
        raise ValueError(f"JSON文件 '{os.path.basename(json_path)}' 中缺少关键字段: {e}")
    except Exception as e:
        # 捕获其他潜在错误（如模型加载失败、torch错误等）并重新抛出
        raise Exception(f"处理文件 '{os.path.basename(json_path)}' 时发生未知错误: {e}")

# ==============================================================================
# 使用示例: 当该脚本被直接运行时执行
# ==============================================================================

if __name__ == "__main__":
    # --- 配置路径 ---
    # 请根据您的实际情况修改这里的路径
    MODEL_FILE_PATH = "/amax/2020/hx2024/labtask/yolov10/useful/classroom_score_model.pth"
    JSON_FILE_PATH = "/amax/2020/hx2024/labtask/yolov10/useful/test_output/stream0-大脑的奥秘_付悦1-20211129162208_20211129171628_3259/backend_file/backend.json"  # 假设这是您想测试的JSON文件
    
    print("-" * 50)
    print(f"模型文件: {MODEL_FILE_PATH}")
    print(f"目标JSON: {JSON_FILE_PATH}")
    print("-" * 50)
    
    # --- 调用函数并处理结果 ---
    try:
        # 调用核心函数获取分数
        score = get_score(MODEL_FILE_PATH, JSON_FILE_PATH)
        
        # 打印结果
        print("\n✅ 推理成功！")
        print(f"   文件 '{os.path.basename(JSON_FILE_PATH)}' 的预测分数是: {score:.2f}")

    except (FileNotFoundError, ValueError, Exception) as error:
        # 捕获函数可能抛出的所有错误并打印
        print(f"\n❌ 推理失败！")
        print(f"   错误原因: {error}")