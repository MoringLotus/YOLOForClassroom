import json
import os
import cv2
from ultralytics import YOLOv10
import numpy as np

model_path = None
if model_path is None:
    model = YOLOv10('/amax/2020/hx2024/labtask/yolov10/runs/detect/train22/weights/best.pt')
else:
    model = YOLOv10(model_path)

# 教师行为定义
head_up_actions = [2, 3, 7, 17]
interaction_action = [1, 2, 8, 15, 17]
focus_action = [1, 2, 3, 5, 7, 10, 11, 12, 17]
teaching_action_ids = [0, 1, 9, 7, 15]


# REGION 全局变量
# 教师的行为集合和对应的权重
teacherActionSet = ['teaching', 'standing','listening',"demonstrating", "analyzing"]
teacherActionWeight = [1,1,1,1,1]
# 学生的行为集合和对应的权重
studentActionSet = ['listening', 'standing',]
studentActionWeight = [1,1,]
# 主判别阈值
distanceThreshold = 1

def normDistance(loc1,loc2,width,height):
    return np.sqrt((loc1[0]-loc2[0])**2/width**2 + (loc1[1]-loc2[1])**2/height**2)
# 初始化YOLO模型

def draw_custom_boxes(image, boxes, class_names, line_thickness=1, font_scale=0.2, font_thickness=1):
    for box in boxes:
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        cls_id = int(box.cls[0].item())
        cls_name = class_names[cls_id]
        
        # 绘制矩形框
        cv2.rectangle(
            image, 
            (int(x1), int(y1)), 
            (int(x2), int(y2)), 
            color=(0, 255, 0),  # 绿色框
            thickness=line_thickness
        )
        
        # 设置文字内容和位置
        text = cls_name
        (text_width, text_height), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness)
        cv2.rectangle(
            image, 
            (int(x1), int(y1) - text_height - baseline), 
            (int(x1) + text_width, int(y1)), 
            color=(0, 255, 0), 
            thickness=-1  # 填充矩形
        )
        cv2.putText(
            image, 
            text, 
            (int(x1), int(y1) - baseline), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            font_scale, 
            (0, 0, 0),  # 黑色文字
            thickness=font_thickness,
            lineType=cv2.LINE_AA
        )
    return image

def draw_custom_boxes(image, boxes, class_names, line_thickness=1, font_scale=0.4, font_thickness=1, alpha=0.9):
    """
    在图像上绘制带有透明度的检测框和标签。

    参数:
        image (numpy.ndarray): 要绘制的图像。
        boxes (list): 检测到的边界框列表，每个边界框包含坐标和类别信息。
        class_names (list): 类别名称列表。
        line_thickness (int, optional): 边界框线条厚度。默认值为1。
        font_scale (float, optional): 标签文字大小。默认值为0.4。
        font_thickness (int, optional): 标签文字厚度。默认值为1。
        alpha (float, optional): 透明度系数（0.0完全透明，1.0完全不透明）。默认值为0.4。

    返回:
        numpy.ndarray: 绘制了检测框和标签的图像。
    """
    # 创建一个与原始图像相同的叠加层
    overlay = image.copy()

    for box in boxes:
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        cls_id = int(box.cls[0].item())
        cls_name = class_names[cls_id]
        
        # 定义颜色（绿色）和标签颜色（黑色）
        box_color = (0, 255, 0)  # 绿色框
        label_bg_color = (0, 255, 0)  # 绿色背景
        label_text_color = (0, 0, 0)  # 黑色文字

        # 绘制半透明的矩形框
        cv2.rectangle(
            overlay, 
            (int(x1), int(y1)), 
            (int(x2), int(y2)), 
            color=box_color, 
            thickness=line_thickness,
            lineType=cv2.LINE_AA  # 使用抗锯齿线型
        )
        
        # 设置标签内容
        text = cls_name
        (text_width, text_height), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness)
        
        # 确保标签背景不会超出图像边界
        text_y = max(int(y1) - text_height - baseline, 0)
        
        # 绘制半透明的标签背景矩形
        cv2.rectangle(
            overlay, 
            (int(x1), text_y), 
            (int(x1) + text_width, int(y1)), 
            color=label_bg_color, 
            thickness=-1  # 填充矩形
        )
        
        # 在叠加层上绘制文字
        cv2.putText(
            overlay, 
            text, 
            (int(x1), int(y1) - baseline), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            font_scale, 
            color=label_text_color, 
            thickness=font_thickness,
            lineType=cv2.LINE_AA
        )
    
    # 将叠加层与原始图像混合
    cv2.addWeighted(overlay, alpha, image, 1 - alpha, 0, image)
    
    return image

def json_to_teaching(jsonData):
        interActiveNum = 0
        answerNum = 0
        width = jsonData['imageWidth']
        height = jsonData['imageHeight']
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
# ENDREGION
def get_json_result(img_path, results):
    boxes = results[0].boxes  # 假设我们处理的是第一个结果
    # 初始化JSON数据结构
    data = {
        "version": "5.2.1",
        "flags": {},
        "shapes": [],
        "imagePath": "output_image.jpg",
        "imageData": "",  # 如果需要，这里可以添加base64编码的图像数据
        "imageHeight": 0,
        "imageWidth": 0
    }
    # 遍历每个边界框并添加到JSON数据中
    for i, box in enumerate(boxes):
        x1, y1, x2, y2 = box.xyxy[0].tolist()  # 将Tensor转换为列表
        cls_id = box.cls[0].item()  # 获取类别ID
        cls_name = results[0].names[int(cls_id)]  # 根据类别ID获取类别名称
        shape = {
            "label": cls_name,
            "points": [[x1, y1], [x2, y2]],
            "group_id": None,
            "description": "",
            "shape_type": "rectangle",
            "flags": {}
        }
        data["shapes"].append(shape)
    from PIL import Image
    # 获取输出图像的尺寸
    with Image.open(img_path) as img:
        data["imageHeight"] = img.height
        data["imageWidth"] = img.width

    return data
    
def yolov10_inference(image, image_size, conf_threshold, model_path):
    source_use_info = {
        "blackboardwriting": 0,
        "using_computer": 0,
        "talking_photo": 0,
        "analyzing": 0,
    }
    single_pic_action_sum = 0
    single_pic_headup_sum = 0
    single_pic_interaction_sum = 0
    single_pic_focus_sum = 0
    single_pic_teaching_interactive_num = 0
    single_pic_answer_num = 0
    single_pic_teaching_sum = {action_id: 0 for action_id in teaching_action_ids}
    if image:
        results = model.predict(source=image, imgsz=image_size, conf=0.1)
        
        cls_array = results[0].boxes.cls.cpu().numpy().tolist()
        single_pic_action_sum += len(cls_array)
        json_data = get_json_result(image, results)
        single_pic_teaching_interactive_num, single_pic_answer_num = json_to_teaching(json_data)
        
        for cls in cls_array:
            if cls in head_up_actions:
                single_pic_headup_sum += 1
            if cls in interaction_action:
                single_pic_interaction_sum += 1
            if cls in focus_action:
                single_pic_focus_sum += 1
            if cls in teaching_action_ids:
                single_pic_teaching_sum[cls] += 1
                
        original_image = cv2.imread(image)
        boxes = results[0].boxes
        # 绘制自定义检测框和文字
        annotated_image = draw_custom_boxes(original_image, boxes, results[0].names, line_thickness=3, font_scale=1.0, font_thickness=2, alpha=0.5)
        # 生成输出文件名并保存
        base_filename = os.path.basename(image)
        output_folder = os.path.dirname(image)
        output_filename = os.path.splitext(base_filename)[0] + "_predict" + os.path.splitext(base_filename)[1]
        output_image_path = os.path.join(output_folder, output_filename)
        cv2.imwrite(output_image_path, annotated_image)
        
    return single_pic_action_sum, single_pic_headup_sum, single_pic_interaction_sum, single_pic_focus_sum, single_pic_teaching_sum, single_pic_teaching_interactive_num, single_pic_answer_num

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
    
    all_action_sums = []
    headup_action_sums = []
    focus_action_sums = []
    interaction_action_sums = []
    teaching_action_sums = []
    
    teaching_interactive_sums = []
    answer_sums = []

    for filename in os.listdir(dir_path):
        count_num += 1
        if filename.endswith(('.jpg', '.jpeg', '.png', '.bmp')):  # 检查文件扩展名
            file_path = os.path.join(dir_path, filename)
            # 进行YOLOv10推理
            single_pic_action_sum, single_pic_headup_sum, single_pic_interaction_sum, single_pic_focus_sum, single_pic_teaching_sum, single_pic_teaching_interactive_num, single_pic_answer_num = yolov10_inference(file_path, 640, 0.2, None)
            
            # 累加到20分钟的统计变量
            all_action_sum_20 += single_pic_action_sum
            headup_action_sum_20 += single_pic_headup_sum
            focus_action_sum_20 += single_pic_focus_sum
            interaction_action_sum_20 += single_pic_interaction_sum
            answer_num_20 += single_pic_answer_num
            teaching_interactive_num_20 += single_pic_teaching_interactive_num
            for action_id, count in single_pic_teaching_sum.items():
                teaching_action_sum_20[action_id] += count
            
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
                # 重置统计变量
                all_action_sum_20 = 0
                headup_action_sum_20 = 0
                focus_action_sum_20 = 0
                interaction_action_sum_20 = 0
                teaching_action_sum_20 = {action_id: 0 for action_id in teaching_action_ids}
                teaching_interactive_num_20 = 0
                answer_num_20 = 0

    # 如果最后不足20分钟的图片，也保存其结果
    if count_num % images_in_20_min != 0:
        all_action_sums.append(all_action_sum_20)
        headup_action_sums.append(headup_action_sum_20)
        focus_action_sums.append(focus_action_sum_20)
        interaction_action_sums.append(interaction_action_sum_20)
        teaching_action_sums.append(dict(teaching_action_sum_20))  # 添加剩余的教学行为统计
        teaching_interactive_sums.append(teaching_interactive_num_20)
        answer_sums.append(answer_num_20)
    return all_action_sums, headup_action_sums, focus_action_sums, interaction_action_sums, teaching_action_sums, teaching_interactive_sums, answer_sums

def classify_teaching_style(teaching_actions):
    total_actions = sum(teaching_actions.values())
    if total_actions == 0:
        return "其他教学风格"
    percentages = {key: (count / total_actions * 100) for key, count in teaching_actions.items()}
    if percentages[0] > 0:
        return "讲授式教学风格"
    elif percentages[9] >= percentages[7] :
        return "启发式教学风格"
    elif percentages[9] < percentages[7]  :
        return "互动式教学风格"
    else:
        return "混合式教学风格"
    
    
import logging
# 配置日志
logging.basicConfig(filename='teaching_behavior_log_final.log', level=logging.INFO, format='%(asctime)s - %(message)s')

if __name__ == '__main__':
    all_action_sums, headup_action_sums, focus_action_sums, interaction_action_sums, teaching_action_sums, teaching_interactive_sums, answer_sums = getFinalResultDir("/amax/2020/hx2024/labtask/yolov10/video_sb/frame/plusC1")
    all_stats = []
    # 输出评教
    teaching_action = {0:0, 1:0, 9:0, 7:0, 15:0}
    
    # 打印结果
    for i, (all_actions, headups, focuses, interactions, teachings, teaching_interactive, answer) in enumerate(zip(all_action_sums, headup_action_sums, focus_action_sums, interaction_action_sums, teaching_action_sums, teaching_interactive_sums, answer_sums)):
        teaching_action_name = {}
        teaching_action_name = {
            0: "blackboardwriting",
            1: "demonstrating",
            9: "teaching",
            7: "standing",
            15: "analyzing"
        }
        for action_id, count in teachings.items():
            print(f"教学行为 {teaching_action_name[action_id]}: {count} ")
        print(f"课堂互动频率 :{teaching_interactive / all_actions} ")
        print(f"师生问答频率 :{answer / all_actions } ")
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
        #for action_id, count in teachings.items():
            #logging.info(f"教学行为 {teaching_action_name[action_id]}: {count} 秒")
        # 记录课堂互动频率和师生问答频率
        #logging.info(f"师生问答频率 :{answer / all_actions}\n")
       
        # if i >= 5 and i % 5 == 0:
        #     for key in teachings:
        #         teaching_per_5min[key] += teachings[key]
        #     style_teaching = classify_teaching_style(teaching_per_5min)
        #     teaching_per_5min = {0:0, 1:0, 9:0, 7:0, 15:0}
        #     stats = {
        #         "时间":f"第 {i - 4} 至 {i + 1}分钟时间段",
        #         "抬头率": f"{headups / all_actions * 100} %",
        #         "互动提示": interactions,
        #         "课堂专注度": f"{focuses / all_actions * 100} %",
        #         "互动均衡率": f"{teaching_interactive / all_actions}",
        #         "教学行为": {teaching_action_name[action_id]: count for action_id, count in teachings.items()},
        #         "师生问答频率": f"{answer / all_actions}",
        #         "教学风格": style_teaching
        #     }
        #     all_stats.append(stats)
        # else: 
        for key in teachings:
            teaching_action[key] += teachings[key]
        
        stats = {
        "时间":f"第 {i+1} 分钟时间段",
        "抬头率": f"{headups / all_actions * 100} %",
        "互动提示": interactions,
        "课堂专注度": f"{focuses / all_actions * 100} %",
        "互动均衡率": f"{teaching_interactive / all_actions}",
        "教学行为": {teaching_action_name[action_id]: count for action_id, count in teachings.items()},
        "师生问答频率": f"{answer / all_actions}",
        "教学风格": f"{classify_teaching_style(teaching_action)}"
        }
        all_stats.append(stats)
            # 将统计
        
    if os.path.exists('teaching_stats_plusC1.json'):
        os.remove('teaching_stats_plusC1.json')
    else:
        os.makedirs('teaching_stats_plusC1.json')
    with open('teaching_stats_plusC1.json', 'w', encoding='utf-8') as f:
        json.dump(all_stats, f, ensure_ascii=False, indent=4)
        