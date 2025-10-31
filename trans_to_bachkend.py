import json
import sys
import re
import os
BASE_URL_PROCESSED = "http://121.48.165.77:11451/"
BASE_URL_UNPROCESSED = "/uploads/"
def trans_to_backend(input_data, evaluation_txt, suggestion_txt, video_name, save_path):
    converted_data = convert_class_data(input_data)
    converted_data["evaluation"] = evaluation_txt
    converted_data["suggestions"] = suggestion_txt
    # converted_data["original_video_url"] = BASE_URL_PROCESSED + video_name
    converted_data["analysis_video_url"] = BASE_URL_PROCESSED + video_name
    converted_data["original_video_url"] = BASE_URL_UNPROCESSED + video_name
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
        # 3. 保存为JSON（带中文编码和格式化）
    with open(save_path + 'backend.json', 'w', encoding='utf-8') as f:
        json.dump(converted_data, f, ensure_ascii=False, indent=2)
    print(f"数据已成功保存至 {save_path}")
    return True

def extract_end_time(time_str):
    """从时间字符串中提取结束时间数值"""
    match = re.search(r'第\s*(\d+)\s*至\s*(\d+)\s*分钟时间段', time_str)
    if match:
        return int(match.group(2))
    return None

def convert_class_data(input_data):
    """将课堂数据从原始格式转换为目标格式"""
    # 提取每个时间段的结束时间作为x轴
    with open(input_data, 'r', encoding='utf-8') as file:
        json_data = json.load(file)  # 直接解析为 Python 字典/列表
    input_data = json_data
    x_axis = [extract_end_time(item["时间"]) for item in input_data]
    
    teaching_metrics = {
        "qa_frequency": {
            "title": "师生问答频率分析",
            "x_axis": x_axis,
            "y_axis": [item["师生问答频率"] for item in input_data],
            "x_label": "时间(分钟)",
            "y_label": "占比(%)"
        },
        "teaching_resource_usage": {
            "title": "教学资源使用情况",
            "x_axis": ["黑板", "多媒体", "电脑", "教材"],
            "y_axis": [0, 0, 0, 0],  # 初始化资源使用次数
            "y_label": "占比(%)"
        },
        "class_interaction_frequency": {
            "title": "课堂互动频率分析",
            "x_axis": x_axis,
            "y_axis": [item["互动均衡率"] for item in input_data],
            "x_label": "时间(分钟)",
            "y_label": "次数"
        },
        "teaching_behavior_distribution": {
            "title": "教学行为分配",
            "x_axis": ["板书", "演示", "讲授", "站立", "分析"],
            "y_axis": [0, 0, 0, 0, 0],  # 初始化教学行为次数
            "y_label": "占比(%)"
        }
    }
    
    learning_metrics = {
        "head_up_rate": {
            "title": "抬头率分析",
            "x_axis": x_axis,
            "y_axis": [item["抬头率"] for item in input_data],
            "x_label": "时间(分钟)",
            "y_label": "占比(%)"
        },
        "class_concentration": {
            "title": "课堂专注度分析",
            "x_axis": x_axis,
            "y_axis": [item["课堂专注度"] for item in input_data],
            "x_label": "时间(分钟)",
            "y_label": "得分"
        },
        "interaction_prompts": {
            "title": "互动提示分析",
            "x_axis": x_axis,
            "y_axis": [item["互动提示"] for item in input_data],
            "x_label": "时间(分钟)",
            "y_label": "次数"
        }
    }
    
    # 计算教学资源使用情况汇总
    for item in input_data:
        resources = item["教学资源使用情况"]
        teaching_metrics["teaching_resource_usage"]["y_axis"][0] += resources["黑板"]
        teaching_metrics["teaching_resource_usage"]["y_axis"][1] += resources["多媒体"]
        teaching_metrics["teaching_resource_usage"]["y_axis"][2] += resources["电脑"]
        teaching_metrics["teaching_resource_usage"]["y_axis"][3] += resources["教材"]
    
    # 计算教学行为分布汇总
    for item in input_data:
        behaviors = item["教学行为"]
        teaching_metrics["teaching_behavior_distribution"]["y_axis"][0] += behaviors["blackboardwriting"]
        teaching_metrics["teaching_behavior_distribution"]["y_axis"][1] += behaviors["demonstrating"]
        teaching_metrics["teaching_behavior_distribution"]["y_axis"][2] += behaviors["teaching"]
        teaching_metrics["teaching_behavior_distribution"]["y_axis"][3] += behaviors["standing"]
        teaching_metrics["teaching_behavior_distribution"]["y_axis"][4] += behaviors["analyzing"]
    
    # 将教学行为次数转换为百分比
    total_behavior = sum(teaching_metrics["teaching_behavior_distribution"]["y_axis"])
    if total_behavior > 0:
        teaching_metrics["teaching_behavior_distribution"]["y_axis"] = [
            round((value / total_behavior) * 100, 1) for value in teaching_metrics["teaching_behavior_distribution"]["y_axis"]
        ]
    
    # 将教学资源使用情况转换为百分比
    total_resources = sum(teaching_metrics["teaching_resource_usage"]["y_axis"])
    if total_resources > 0:
        teaching_metrics["teaching_resource_usage"]["y_axis"] = [
            round((value / total_resources) * 100, 1) for value in teaching_metrics["teaching_resource_usage"]["y_axis"]
        ]
    
    return {
        "teaching_metrics": teaching_metrics,
        "learning_metrics": learning_metrics
    }

def read_evaluation_file(file_path):
    """读取评价信息文件内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"错误: 评价文件 {file_path} 未找到")
        sys.exit(1)
    except Exception as e:
        print(f"读取评价文件时出错: {e}")
        sys.exit(1)

def main():
    """主函数，处理命令行参数并执行转换"""
    if len(sys.argv) < 3:
        print("使用方法: python class_data_converter.py <input_json> <evaluation_txt> [output_json]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    evaluation_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else "output.json"
    
    try:
        # 读取输入文件
        with open(input_file, 'r', encoding='utf-8') as f:
            input_data = json.load(f)
        
        # 读取评价信息
        evaluation_text = read_evaluation_file(evaluation_file)
        
        # 转换数据
        converted_data = convert_class_data(input_data)
        
        # 添加评价信息
        converted_data["evaluation"] = evaluation_text
        
        # 写入输出文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(converted_data, f, ensure_ascii=False, indent=4)
        
        print(f"数据已成功转换并保存到 {output_file}")
        
    except FileNotFoundError:
        print(f"错误: 文件 {input_file} 未找到")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"错误: 文件 {input_file} 不是有效的JSON格式")
        sys.exit(1)
    except Exception as e:
        print(f"发生未知错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()    