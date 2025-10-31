from json import encoder
import cv2
import tempfile
from ultralytics import YOLO
import base64
import json
from PIL import Image
from ultralytics.models.yolo.model import YOLO
import torch
from copy import deepcopy
import torch

def selective_nms(results1, results2, iou_threshold=0.4):
    """
    删除results2中与results1重叠超过阈值的框（安全版本）
    
    Args:
        results1: 黑板检测结果
        results2: YOLO检测结果
        iou_threshold: 重叠阈值（默认0.4）
    
    Returns:
        修改后的results2对象（已删除重叠框）
    """
    # 1. 获取检测框坐标
    try:
        boxes1 = results1[0].boxes.xyxy.cpu()
        boxes2 = results2[0].boxes.xyxy.cpu()
    except AttributeError:
        # 如果属性不存在，直接返回原始结果
        return deepcopy(results2)
    
    # 2. 如果任一结果为空，直接返回原始结果
    if len(boxes1) == 0 or len(boxes2) == 0:
        return deepcopy(results2)
    
    # 3. 计算IOU矩阵 [N1, N2]
    iou_matrix = box_iou(boxes1, boxes2)
    
    # 4. 标记需要保留的框（与任何results1框IOU <= 阈值）
    keep_mask = ~(iou_matrix > iou_threshold).any(dim=0)
    
    # 5. 创建新的结果对象（通过重建Boxes对象）
    new_results = deepcopy(results2)
    
    # 6. 重建Boxes对象（安全方法）
    # 获取需要保留的数据
    keep_indices = torch.where(keep_mask)[0]
    
    # 原始Boxes类型
    BoxesClass = type(new_results[0].boxes)
    
    # 创建新的Boxes对象
    new_boxes = BoxesClass(
        # 只保留需要的框
        xyxy=new_results[0].boxes.xyxy[keep_indices],
        # 保留置信度（如果存在）
        conf=getattr(new_results[0].boxes, 'conf', None)[keep_indices] if hasattr(new_results[0].boxes, 'conf') else None,
        # 保留类别（如果存在）
        cls=getattr(new_results[0].boxes, 'cls', None)[keep_indices] if hasattr(new_results[0].boxes, 'cls') else None,
        # 保留原始形状（如果存在）
        orig_shape=getattr(new_results[0].boxes, 'orig_shape', None),
        # 数据属性（如果存在）
        data=getattr(new_results[0].boxes, 'data', None)[keep_indices] if hasattr(new_results[0].boxes, 'data') else None
    )
    
    # 将新Boxes对象赋回结果
    new_results[0].boxes = new_boxes
    
    return new_results


def box_iou(boxes1, boxes2):
    """
    计算两组框之间的IOU矩阵
    boxes1: [N1,4], boxes2: [N2,4]
    返回: [N1,N2] IOU矩阵
    """
    # 计算交集区域
    lt = torch.max(boxes1[:, None, :2], boxes2[:, :2])  # [N1,N2,2]
    rb = torch.min(boxes1[:, None, 2:], boxes2[:, 2:])  # [N1,N2,2]
    
    wh = (rb - lt).clamp(min=0)  # [N1,N2,2]
    inter = wh[:, :, 0] * wh[:, :, 1]  # [N1,N2]
    
    # 计算各自面积
    area1 = (boxes1[:, 2] - boxes1[:, 0]) * (boxes1[:, 3] - boxes1[:, 1])  # [N1]
    area2 = (boxes2[:, 2] - boxes2[:, 0]) * (boxes2[:, 3] - boxes2[:, 1])  # [N2]
    
    # 计算并集
    union = area1[:, None] + area2 - inter
    
    return inter / union

def yolov10_inference(image, image_size, conf_threshold, model_path: str = None):
    if model_path == None:
        model = YOLO('/amax/2020/hx2024/labtask/yolov10/runs/detect/train22/weights/best.pt')
        model.to("cuda:0")
    else:
        model = YOLO(model_path)
    if image:
        results = model.predict(source=image, imgsz=image_size, conf=conf_threshold)
        return results

def blackboard_inference(image, image_size, conf_threshold, model_path: str = None):
    if model_path == None:
        model = YOLO('/amax/2020/hx2024/sementical_segmentation/ultralytics/runs/detect/train12/weights/best.pt')
        model.to("cuda:1")
    else:
        model = YOLO(model_path)
    if image:
        results = model.predict(source=image, imgsz=image_size, conf=conf_threshold)
        return results
from ultralytics.engine.results import Results
def manual_merge(results_blackboard, results_all):
    # """手动合并boxes数据"""
    # # 获取第一个结果的boxes数据
    # boxes1 = results_blackboard[0].boxes.data.to('cpu') # [N,6] tensor (x1,y1,x2,y2,conf,cls)
    # boxes2 = results_all[0].boxes.data.to('cpu')
    
    # # 合并tensor
    # merged_boxes = torch.cat([boxes1, boxes2], dim=0)
    
    # # 构建新的Results对象
    # new_results = Results(
    #     orig_img=results_all[0].orig_img,
    #     path=results_all[0].path,
    #     names=results_all[0].names,
    #     boxes=merged_boxes
    # )
    # return new_results
    """
    过滤results2中与results1重叠的框，然后合并两个结果
    
    Args:
        results1: 优先保留的检测结果（黑板检测）
        results2: 需要过滤的检测结果（YOLO检测）
        iou_threshold: IOU阈值（默认0.4）
        
    Returns:
        合并后的Results对象
    """
    # 1. 获取数据（确保在CPU上）
    iou_threshold = 0.4

    boxes1 = results_blackboard[0].boxes.data.to('cpu')  # [N1,6] (x1,y1,x2,y2,conf,cls)
    boxes2 = results_all[0].boxes.data.to('cpu')  # [N2,6]
    
    # 2. 过滤results2中与results1重叠的框
    if len(boxes1) > 0 and len(boxes2) > 0:
        # 提取坐标部分（前4列）
        coord1 = boxes1[:, :4]
        coord2 = boxes2[:, :4]
        
        # 计算IOU矩阵 [N1,N2]
        iou_matrix = box_iou(coord1, coord2)
        
        # 标记需要保留的框（不与results1重叠）
        keep_mask = ~(iou_matrix > iou_threshold).any(dim=0)
        filtered_boxes2 = boxes2[keep_mask]
    else:
        filtered_boxes2 = boxes2  # 无需过滤
    
    # 3. 合并结果
    merged_boxes = torch.cat([boxes1, filtered_boxes2], dim=0)
    
    # 4. 构建新的Results对象
    new_results = Results(
        orig_img=deepcopy(results_all[0].orig_img),
        path=results_all[0].path,
        names=results_all[0].names,
        boxes=merged_boxes
    )
    
    return new_results  # 保持结果列表格式

def get_json_result(img_path, output_path):
    # results = yolov10_inference(img_path, 640, 0.2)
    
    # boxes = results[0].boxes  # 假设我们处理的是第一个结果
    results1 = blackboard_inference(img_path, 640, 0.2)
    results2 = yolov10_inference(img_path, 640, 0.2)

    results = manual_merge(results1, results2)
    boxes = results[0].boxes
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
    # 获取输出图像的尺寸 为了推理速度先取消了
    # with Image.open("output_image.jpg") as img:
    #     data["imageHeight"] = img.height
    #     data["imageWidth"] = img.width

    # with Image.open(img_path) as original_image:
    #     buffered = original_image.tobytes()
    #     img_base64 = base64.b64encode(buffered).decode('utf-8')
    #     data["imageData"] = img_base64
    # 将JSON数据转换为字符串
    json_data = json.dumps(data, indent=4)
    # 保存JSON数据到文件（如果需要）
    with open('output.json', 'w') as f:
        f.write(json_data)
    # 绘制检测结果并保存图片
    results[0].plot()  # 绘制检测框和类别标签
    results[0].save("output_image.jpg")  # 保存图片到文件


#if __name__ == '__main__':
    # results = yolov10_inference("/amax/2020/hx2024/labtask/yolov10/15142.jpg", 640, 0.2)
    # boxes = results[0].boxes  # 假设我们处理的是第一个结果
    # # 遍历每个边界框并打印坐标和类别
    # for i, box in enumerate(boxes):
    #     x1, y1, x2, y2 = box.xyxy[0]  # 获取单个边界框的坐标
    #     cls_id = box.cls[0].item()  # 获取类别ID
    #     cls_name = results[0].names[int(cls_id)]  # 根据类别ID获取类别名称
    #     print(f"Box {i} coordinates: x1={x1}, y1={y1}, x2={x2}, y2={y2}, Class ID: {cls_id}, Class Name: {cls_name}")
    #     # 绘制检测结果并保存图片
    # results[0].plot()  # 绘制检测框和类别标签
    # results[0].save("output_image.jpg")  # 保存图片到文件
    # from PIL import Image
    # with Image.open("output_image.jpg") as img:
    #     width, height = img.size
    #     print(f"The size of the saved image 'output_image.jpg' is: {width}x{height}")
# def getFinalResultDir(self, dir_path):
    #     results = yolov10_inference("/amax/2020/hx2024/labtask/yolov10/15142.jpg", 640, 0.2, None)
    #     boxes = results[0].boxes  # 假设我们处理的是第一个结果
    #     # 初始化JSON数据结构
    #     data = {
    #         "version": "5.2.1",
    #         "flags": {},
    #         "shapes": [],
    #         "imagePath": "output_image.jpg",
    #         "imageData": "",  # 如果需要，这里可以添加base64编码的图像数据
    #         "imageHeight": 0,
    #         "imageWidth": 0
    #     }

    #     # 遍历每个边界框并添加到JSON数据中
    #     for i, box in enumerate(boxes):
    #         x1, y1, x2, y2 = box.xyxy[0].tolist()  # 将Tensor转换为列表
    #         cls_id = box.cls[0].item()  # 获取类别ID
    #         cls_name = results[0].names[int(cls_id)]  # 根据类别ID获取类别名称
    #         shape = {
    #             "label": cls_name,
    #             "points": [[x1, y1], [x2, y2]],
    #             "group_id": None,
    #             "description": "",
    #             "shape_type": "rectangle",
    #             "flags": {}
    #         }
    #         data["shapes"].append(shape)
    #     from PIL import Image
    #     # 获取输出图像的尺寸
    #     with Image.open("output_image.jpg") as img:
    #         data["imageHeight"] = img.height
    #         data["imageWidth"] = img.width
    #     import base64
    #     with Image.open("/amax/2020/hx2024/labtask/yolov10/15142.jpg") as original_image:
    #         buffered = original_image.tobytes()
    #         img_base64 = base64.b64encode(buffered).decode('utf-8')
    #         data["imageData"] = img_base64
                
    #     import json
    #     # 将JSON数据转换为字符串
    #     json_data = json.dumps(data, indent=4)
    #     # 保存JSON数据到文件（如果需要）
    #     with open('output.json', 'w') as f:
    #         f.write(json_data)
    #     # 绘制检测结果并保存图片
    #     results[0].plot()  # 绘制检测框和类别标签
    #     results[0].save("output_image.jpg")  # 保存图片到文件
    # import os

import os

# def encode_image_to_base64(image_path, output_file):
#     try:
#         # 读取图片
#         image = cv2.imread(image_path)
#         if image is None:
#             raise FileNotFoundError(f"无法读取图片文件 {image_path}")

#         # 将图片编码为JPEG格式
#         _, buffer = cv2.imencode('.jpg', image)

#         # 将字节流转换为Base64编码
#         base64_byte = base64.b64encode(buffer.tobytes())

#         # 将Base64编码写入到文件
#         with open(output_file, 'w') as f:
#             f.write(base64_byte.decode('utf-8'))

#         print(f"图片已成功编码并保存到 {output_file}")

#     except FileNotFoundError as fnf_error:
#         print(fnf_error)
#     except Exception as e:
#         print(f"处理图片时出错: {e}")
        
def getFinalResultDir(dir_path, output_path):
    # 遍历文件夹中的所有文件
    for filename in os.listdir(dir_path):
        if filename.endswith(('.jpg', '.jpeg', '.png', '.bmp')):  # 检查文件扩展名
            file_path = os.path.join(dir_path, filename)
            # results = yolov10_inference(file_path, 640, 0.2, None)

            # boxes = results[0].boxes  # 假设我们处理的是第一个结果
            # results1 = blackboard_inference(file_path, 640, 0.2)
            # results2 = yolov10_inference(file_path, 640, 0.2)

            # TODO: WRITE A NMS ALGORITHM
            results1 = blackboard_inference(file_path, 640, 0.2)
            results2 = yolov10_inference(file_path, 640, 0.2)
            # filtered_results2 = selective_nms(results1, results2, iou_threshold = 0.4)

            results = manual_merge(results1, results2)
            boxes = results.boxes

            # results = manual_merge(results1, results2)
            # boxes = results.boxes
            # 初始化JSON数据结构
            data = {
                "version": "5.2.1",
                "flags": {},
                "shapes": [],
                "imagePath": filename,
                "imageData": "",  # 如果需要，这里可以添加base64编码的图像数据
                "imageHeight": 0,
                "imageWidth": 0
            }
            names_map = results2[0].names
            # 遍历每个边界框并添加到JSON数据中
            for i, box in enumerate(boxes):
                x1, y1, x2, y2 = box.xyxy[0].tolist()  # 将Tensor转换为列表
                cls_id = box.cls[0].item()  # 获取类别ID
                cls_name = results2[0].names[int(cls_id)]  # 根据类别ID获取类别名称
                shape = {
                    "label": cls_name,
                    "points": [[x1, y1], [x2, y2]],
                    "group_id": None,
                    "description": "",
                    "shape_type": "rectangle",
                    "flags": {}
                }
                data["shapes"].append(shape)

            # 获取输出图像的尺寸
            with Image.open(file_path) as img:
                data["imageHeight"] = img.height
                data["imageWidth"] = img.width

            # 将原始图像转换为base64编码
            # with Image.open(file_path) as original_image:
            #     buffered = original_image.tobytes()
            #     img_base64 = base64.b64encode(buffered).decode('utf-8')
            #     data["imageData"] = img_base64
                
            with open(file_path, "rb") as f:
                image_data = f.read()
                # 对图片数据进行 Base64 编码，并转换为字符串
                encoded_data = base64.b64encode(image_data).decode("utf-8")           
                # 构造 JSON 数据
                data["imageData"] = encoded_data
                
            
            # 将JSON数据转换为字符串
            json_data = json.dumps(data, indent=4)

            # 保存JSON数据到文件（如果需要）
            output_json_path = os.path.join(output_path + "/result_json",f"{os.path.splitext(filename)[0]}.json")
            if not os.path.exists(os.path.dirname(output_json_path)):
                os.makedirs(os.path.dirname(output_json_path))
            with open(output_json_path, 'w') as f:
                f.write(json_data)

            # 绘制检测结果并保存图片
            results.plot()  # 绘制检测框和类别标签
            output_image_path = os.path.join(output_path + "/result_img", f"{os.path.splitext(filename)[0]}_detected.jpg")
            if not os.path.exists(os.path.dirname(output_image_path)):
                os.makedirs(os.path.dirname(output_image_path))
            results.save(output_image_path)  # 保存图片到文
            

if __name__ == '__main__':
    getFinalResultDir("/amax/2020/output/ca0fc0a-stream0-信号与系统_许林峰-1920x1080_30fps_120gop_4096kbps_vbr_avc-320k_16bits_stereo_48khz_aac-20210305101447_20210305115818_6211/frames"
                      , "123")
