from operator import ge
import os
import numpy as np

def summarize_every_five_minutes(data):
    results = []
    interval = 5
    total_intervals = len(data) // interval

    # 处理每5分钟的数据
    for i in range(total_intervals):
        start = i * interval
        end = (i + 1) * interval
        summary = {
            "时间": f"第 {start + 1} 至 {end} 分钟时间段",
            "抬头率": 0,
            "互动提示": 0,
            "课堂专注度": 0,
            "互动均衡率": 0,
            "教学行为": {
                "blackboardwriting": 0,
                "demonstrating": 0,
                "teaching": 0,
                "standing": 0,
                "analyzing": 0
            },
            "教学资源使用情况":{
                "黑板": 0,
                "多媒体": 0,
                "电脑":0,
                "教材":0,
            },
            "师生问答频率": 0,
        }

        for minute_data in data[start:end]:
            summary["抬头率"] += float(minute_data["抬头率"].rstrip(" %"))
            summary["互动提示"] += minute_data["互动提示"]
            summary["课堂专注度"] += float(minute_data["课堂专注度"].rstrip(" %"))
            summary["互动均衡率"] += float(minute_data["互动均衡率"])
            summary["师生问答频率"] += float(minute_data["师生问答频率"].rstrip(" %"))

            for behavior in summary["教学行为"]:
                summary["教学行为"][behavior] += minute_data["教学行为"][behavior]
            for source in summary["教学资源使用情况"]:
                summary["教学资源使用情况"][source] += minute_data["教学资源使用情况"][source]
        # 计算平均值
        summary["抬头率"] /= interval
        summary["课堂专注度"] /= interval
        summary["互动均衡率"] /= interval
        summary["师生问答频率"] /= interval

        results.append(summary)

    # 处理最后不足5分钟的数据
    if len(data) % interval != 0:
        start = total_intervals * interval
        summary = {
            "时间": f"第 {start + 1} 至 {len(data)} 分钟时间段",
            "抬头率": 0,
            "互动提示": 0,
            "课堂专注度": 0,
            "互动均衡率": 0,
            "教学行为": {
                "blackboardwriting": 0,
                "demonstrating": 0,
                "teaching": 0,
                "standing": 0,
                "analyzing": 0
            },
            "教学资源使用情况":{
                "黑板": 0,
                "多媒体": 0,
                "电脑":0,
                "教材":0,
            },
            "师生问答频率": 0
        }

        for minute_data in data[start:]:
            summary["抬头率"] += float(minute_data["抬头率"].rstrip(" %"))
            summary["互动提示"] += minute_data["互动提示"]
            summary["课堂专注度"] += float(minute_data["课堂专注度"].rstrip(" %"))
            summary["互动均衡率"] += float(minute_data["互动均衡率"])
            summary["师生问答频率"] += float(minute_data["师生问答频率"].rstrip(" %"))

            for behavior in summary["教学行为"]:
                summary["教学行为"][behavior] += minute_data["教学行为"][behavior]
            for source in summary["教学资源使用情况"]:
                summary["教学资源使用情况"][source] += minute_data["教学资源使用情况"][source]

        # 计算平均值
        remaining_minutes = len(data) - start
        summary["抬头率"] /= remaining_minutes
        summary["课堂专注度"] /= remaining_minutes
        summary["互动均衡率"] /= remaining_minutes
        summary["师生问答频率"] /= remaining_minutes

        results.append(summary)

    return results

    # 0: blackboardwriting
    # 1: demonstrating
    # 2: handsup
    # 3: listening
    # 4: playingphone
    # 5: reading
    # 6: sleeping
    # 7: standing
    # 8: talking
    # 9: teaching
    # 10: usingcomputers
    # 11: writing
    # 12: using_pad
    # 13: scratching_head
    # 14: yawning 
    # 15: analyzing
    # 16: drinking
    # 17: taking_photos
    # 18: eating

head_up_actions = ["handsup", "listening", "standing", "taking_photos"]
interaction_action = ["demonstrating", "handsup", "talking", "analyzing", "taking_photos"]
focus_action = ["demonstrating", "handsup", "listening", "reading", "standing", "usingcomputers", "writing", "using_pad", "taking_photos"]
teaching_action_ids = ["blackboardwriting", "demonstrating", "teaching", "standing", "analyzing"]
source_use_class = [["blackboardwriting", ], ["demonstrating", "analyzing", "listening"], ['usingcomputers','using_pad'], ['writing', 'reading']]

import json
import os
import cv2
import numpy as np

# 定义行为类别
# head_up_actions = [2, 3, 7, 17]
# interaction_action = [1, 2, 8, 15, 17]
# focus_action = [1, 2, 3, 5, 7, 10, 11, 12, 17]
# teaching_action_ids = [0, 1, 9, 7, 15]

def normDistance(loc1,loc2,width,height):
    return np.sqrt((loc1[0]-loc2[0])**2/width**2 + (loc1[1]-loc2[1])**2/height**2)
from PIL import Image
import json
import os

def get_image_dimensions(image_path):
    with Image.open(image_path) as img:
        width, height = img.size
    return width, height

def json_to_teaching(jsonData):
        interActiveNum = 0
        answerNum = 0
        width, height = 3000, 3000
        # width = jsonData['imageWidth']
        # height = jsonData['imageHeight']
        # 寻找匹配的教师和学生动作
        for shapeTeacher in jsonData['shapes']:
            if shapeTeacher['label'] in teacherActionSet:
                weightTeacher = teacherActionWeight[teacherActionSet.index(shapeTeacher['label'])]

                for shapeStudent in jsonData['shapes']:
                    if shapeStudent['label'] in studentActionSet:
                        weightStudent = studentActionWeight[studentActionSet.index(shapeStudent['label'])]
                        
                        loc1 = shapeTeacher['points'][0]
                        loc2 = shapeStudent['points'][0]
                        normDis = normDistance(loc1,loc2,width,height)
                        if normDis * weightTeacher * weightStudent < distanceThreshold:
                            interActiveNum += 1

                        if  shapeTeacher['label'] == 'teaching' and \
                            shapeStudent['label'] == 'standing':
                            answerNum += 1
        return interActiveNum, answerNum
    
# 从JSON文件中读取并统计行为类别
def json_inference(json_path):
    single_pic_action_sum = 0
    single_pic_headup_sum = 0
    single_pic_interaction_sum = 0
    single_pic_focus_sum = 0
    single_pic_teaching_interactive_num = 0
    single_pic_answer_num = 0
    single_pic_teaching_sum = {action_id: 0 for action_id in teaching_action_ids}
    source_use_info = {
    "黑板": 0,
    "多媒体": 0,
    "电脑": 0,
    "教材": 0,
    }
    # 加载JSON文件
    with open(json_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)

    # 遍历shapes中的每个标注
    for shape in json_data.get("shapes", []):

        label = shape.get("label")
        single_pic_action_sum += 1  # 总行为数加1
        if label == 'writting':
            pass
        if label in source_use_class[0]:
            if source_use_info['黑板'] == 0:
                source_use_info['黑板'] += 1
        if label in source_use_class[1]:
            if source_use_info['多媒体'] == 0:
                source_use_info['多媒体'] += 1
        if label in source_use_class[2]:
            if source_use_info['电脑'] == 0:
                source_use_info['电脑'] += 1
        if label in source_use_class[3]:
            if source_use_info['教材'] == 0:
                source_use_info['教材'] += 1
        if label in head_up_actions:
            single_pic_headup_sum += 1
        if label in interaction_action:
            single_pic_interaction_sum += 1
        if label in focus_action:
            single_pic_focus_sum += 1
        if label in teaching_action_ids:
            single_pic_teaching_sum[label] += 1

    # 假设json_to_teaching函数返回互动次数和问答次数
    single_pic_teaching_interactive_num, single_pic_answer_num = json_to_teaching(json_data)
    #assert  single_pic_teaching_sum['analyzing'] != source_use_info['analyzing']
    # print(source_use_info)
    # print(single_pic_action_sum, single_pic_headup_sum, single_pic_interaction_sum, single_pic_focus_sum, single_pic_teaching_sum, single_pic_teaching_interactive_num, single_pic_answer_num, source_use_info)
    return single_pic_action_sum, single_pic_headup_sum, single_pic_interaction_sum, single_pic_focus_sum, single_pic_teaching_sum, single_pic_teaching_interactive_num, single_pic_answer_num, source_use_info

# 教师行为定义



# REGION 全局变量
# 教师的行为集合和对应的权重
teacherActionSet = ['teaching', 'standing','listening',"demonstrating", "analyzing"]
teacherActionWeight = [1,1,1,1,1]
# 学生的行为集合和对应的权重
studentActionSet = ['listening', 'standing',]
studentActionWeight = [1,1,]
# 主判别阈值
distanceThreshold = 1


def getFinalResultDir(dir_path):
    count_num = 0
    images_in_20_min = 1 * 60
    # 20分钟的图片数量，假设每秒1帧
    all_action_sum_20 = 0
    headup_action_sum_20 = 0
    focus_action_sum_20 = 0
    interaction_action_sum_20 = 0
    teaching_action_sum_20 = {action_id: 0 for action_id in teaching_action_ids}
    
    teaching_interactive_num_20 = 0
    answer_num_20 = 0
    source_use_info_num_20 = {
    "黑板": 0,
    "多媒体": 0,
    "电脑": 0,
    "教材": 0,
    }

    all_action_sums = []
    headup_action_sums = []
    focus_action_sums = []
    interaction_action_sums = []
    teaching_action_sums = []
    
    teaching_interactive_sums = []
    
    source_use_info_sum = []
    
    
    answer_sums = []
    for filename in os.listdir(dir_path):
        # print(len(all_actio
        if filename.endswith(('.json')):  # 检查文件扩展名
            count_num += 1
            file_path = os.path.join(dir_path, filename)
            # 进行YOLOv10推理
            single_pic_action_sum, single_pic_headup_sum, single_pic_interaction_sum, single_pic_focus_sum, single_pic_teaching_sum, single_pic_teaching_interactive_num, single_pic_answer_num, source_use_info = json_inference(file_path) 
            # 累加到20分钟的统计变量
            all_action_sum_20 += single_pic_action_sum
            headup_action_sum_20 += single_pic_headup_sum
            focus_action_sum_20 += single_pic_focus_sum
            interaction_action_sum_20 += single_pic_interaction_sum
            answer_num_20 += single_pic_answer_num
            teaching_interactive_num_20 += single_pic_teaching_interactive_num
            for action_id, count in single_pic_teaching_sum.items():
                teaching_action_sum_20[action_id] += count
            for source in source_use_info:
                source_use_info_num_20[source] += source_use_info[source]
            
            
            # 每处理完20分钟的图片，保存结果并重置统计变量
            if count_num % images_in_20_min == 0:
                all_action_sums.append(all_action_sum_20)
                headup_action_sums.append(headup_action_sum_20)
                focus_action_sums.append(focus_action_sum_20)
                interaction_action_sums.append(interaction_action_sum_20)
                teaching_action_sums.append(dict(teaching_action_sum_20)) 
                # 确保每次添加的是一个新的字典
                teaching_interactive_sums.append(teaching_interactive_num_20)
                answer_sums.append(answer_num_20)
                source_use_info_sum.append(source_use_info_num_20)
                # 重置统计变量
                all_action_sum_20 = 0
                headup_action_sum_20 = 0
                focus_action_sum_20 = 0
                interaction_action_sum_20 = 0
                teaching_action_sum_20 = {action_id: 0 for action_id in teaching_action_ids}
                teaching_interactive_num_20 = 0
                answer_num_20 = 0
                source_use_info_num_20 = {
                "黑板": 0,
                "多媒体": 0,
                "电脑": 0,
                "教材": 0,
                }
 

    # 如果最后不足20分钟的图片，也保存其结果
    if count_num % images_in_20_min != 0:
        all_action_sums.append(all_action_sum_20)
        headup_action_sums.append(headup_action_sum_20)
        focus_action_sums.append(focus_action_sum_20)
        interaction_action_sums.append(interaction_action_sum_20)
        teaching_action_sums.append(dict(teaching_action_sum_20))  # 添加剩余的教学行为统计
        teaching_interactive_sums.append(teaching_interactive_num_20)
        answer_sums.append(answer_num_20)
        source_use_info_sum.append(source_use_info_num_20)
    return all_action_sums, headup_action_sums, focus_action_sums, interaction_action_sums, teaching_action_sums, teaching_interactive_sums, answer_sums, source_use_info_sum


def generate_json_file(json_path, output_path):
    base_path = ''
    all_action_sums, headup_action_sums, focus_action_sums, interaction_action_sums, teaching_action_sums, teaching_interactive_sums, answer_sums, source_use_info_sum = getFinalResultDir(json_path)
    all_stats = []
    # 输出评教
    teaching_action = {'blackboardwriting':0, "demonstrating":0, "teaching":0, "standing":0, "analyzing":0}
    
    # 打印结果
    for i, (all_actions, headups, focuses, interactions, teachings, teaching_interactive, answer, source_use_info) in enumerate(zip(all_action_sums, headup_action_sums, focus_action_sums, interaction_action_sums, teaching_action_sums, teaching_interactive_sums, answer_sums, source_use_info_sum)):
        teaching_action_name = {}
        teaching_action_name = {
            0: "blackboardwriting",
            1: "demonstrating",
            9: "teaching",
            7: "standing",
            15: "analyzing"
        }
        # for action_id, count in teachings.items():
        #     print(f"教学行为 {teaching_action_name[action_id]}: {count} ")
        # print(f"课堂互动频率 :{teaching_interactive / all_actions} ")
        # print(f"师生问答频率 :{answer / all_actions } ")
        # 记录各类行为帧数

        # 记录抬头率和课堂专注度
        result_json = {}
        result_json['teaching_action_sum'] = teachings
        result_json['headup_action_sum'] = headups
        result_json['interaction_action_sum'] = interactions
        result_json['focus_action_sum'] = focuses

        # 记录教学行为
        teaching_action_name = {
            0: "blackboardwriting",
            1: "demonstrating",
            9: "teaching",
            7: "standing",
            15: "analyzing"
        } 
        for key in teachings:
            teaching_action[key] += teachings[key]
        if all_actions == 0:
            continue
        stats = {
        "时间":f"第 {i+1} 分钟时间段",
        "抬头率": f"{headups / all_actions * 100} %",
        "互动提示": interactions,
        "课堂专注度": f"{focuses / all_actions * 100} %",
        "互动均衡率": f"{teaching_interactive / all_actions}",
        "教学行为": {
        "blackboardwriting": teachings.get('blackboardwriting', 0),
        "demonstrating": teachings.get('demonstrating', 0),
        "teaching": teachings.get('teaching', 0),
        "standing": teachings.get('standing', 0),
        "analyzing": teachings.get('analyzing', 0)
        },
        "师生问答频率": f"{answer / all_actions}",
        "教学资源使用情况":{
            "黑板": source_use_info.get('黑板', 0),
            "多媒体": source_use_info.get('多媒体', 0),
            "电脑": source_use_info.get('电脑', 0),
            "教材": source_use_info.get('教材', 0),
        }
        }
        all_stats.append(stats)

        # key sk-e3f1b810ab564e86ad70954786965dac
    if not os.path.exists(output_path):
        os.makedirs(output_path)
    json_name = output_path + "/teaching_stats_big.json"
    if os.path.exists(json_name):
        os.remove(json_name)

    with open(json_name, 'w', encoding='utf-8') as f:
        json.dump(all_stats, f, ensure_ascii=False, indent=4)
    
    json_file_path = output_path + "/teaching_stats_big.json"
    # # 使用 json.load() 从文件中加载 JSON 数据
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    five_minute_summary = summarize_every_five_minutes(data)


    five_minute_summary = summarize_every_five_minutes(data)

    with open(output_path + "/teaching_stats_per5min.json", 'w', encoding='utf-8') as f:
        json.dump(five_minute_summary, f, ensure_ascii=False, indent=4)

    # # 生成描述
    # from openai import OpenAI
    # client = OpenAI(api_key="sk-8ab669d24e0c47fd977eed2817126a50", base_url="https://api.deepseek.com")
    # response = client.chat.completions.create(
    # model="deepseek-chat",
    # messages=[
    #     {"role": "system", "content": "帮助我分析每5分钟的课堂互动情况，并给出建议"},
    #     {"role": "user", "content": f"请分析以下 JSON 数据：{json.dumps(five_minute_summary, ensure_ascii=False, indent=4)}"},
    # ],
    # stream=False
    # )

    # import subprocess
    # command = ['python', 'json2plt.py', output_path + 'teaching_stats_big_per5min.json']
    # # 执行命令并捕获输出
    # result = subprocess.run(command, capture_output=True, text=True, check=True)

# if __name__ == '__main__':
#     input_path = '/amax/2020/hx2024/labtask/yolov10/video_sb/frame/plusC2/result'
#     output_path = "/amax/2020/hx2024/labtask/yolov10/useful/output_test"
#     generate_json_file(input_path, output_path)