import requests
import json

def request_teaching_records_api(record_id, json_file_path):
    """
    从 JSON 文件读取请求体，并请求教学记录分析结果接口
    
    Args:
        record_id (str): 记录ID，作为URL参数
        json_file_path (str): 存储请求体数据的JSON文件路径
    
    Returns:
        dict: 接口返回的JSON数据
    """
    # 接口URL
    url = "http://121.48.161.190:8002/api/teaching-records/algorithm/analysis-result/"
    
    # 构造查询参数（record_id作为param）
    params = {"record_id": record_id}
    
    # 设置请求头（JSON格式）
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    try:
        # 读取JSON文件
        with open(json_file_path, 'r', encoding='utf-8') as file:
            body_data = json.load(file)  # 解析JSON数据
     
        # print(json.dumps(body_data, ensure_ascii=False))
        # 发送POST请求
        response = requests.post(
            url,
            params=params,  # 查询参数
            json=body_data,  # 直接传入字典，requests会自动转为JSON
            headers=headers
        )
        
        # 检查响应状态码
        print(response.raise_for_status()) # 如果状态码不是200，抛出异常
        
        # 解析返回的JSON数据
        return response.json()
    
    except json.JSONDecodeError as e:
        print(f"JSON文件解析失败: {e}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None
    except Exception as e:
        print(f"未知错误: {e}")
        return None

# 示例调用
if __name__ == "__main__":
    # 示例record_id和JSON文件路径
    record_id = 264
    json_file_path = "/amax/2020/output/IP监控点2_hebin_hebin_20191030202958_20191030205811_5628853/backend_file/backend.json" # 替换为你的JSON文件路径
    # 调用接口
    result = request_teaching_records_api(record_id, json_file_path)
    if result:
        print("接口返回数据:", result)
    