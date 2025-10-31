import cv2
import os
import argparse

def extract_frames_per_second(video_path, output_folder):
    """
    从视频中提取每秒一帧的图片
    
    参数:
        video_path (str): 输入视频文件路径
        output_folder (str): 输出图片的文件夹路径
    """
    # 创建输出文件夹
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # 打开视频文件
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("无法打开视频文件")
        return
    
    # 获取视频帧率和总帧数
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps
    
    print(f"视频信息: {fps:.2f} FPS, 总帧数: {total_frames}, 时长: {duration:.2f}秒")
    
    frame_count = 0
    saved_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # 计算当前时间(秒)
        current_time = frame_count / fps
        
        # 如果是整数秒，保存帧
        if frame_count % int(fps) == 0:
            # 生成文件名: 秒数_帧数.jpg
            filename = f"frame_{int(current_time):04d}.jpg"
            output_path = os.path.join(output_folder, filename)
            cv2.imwrite(output_path, frame)
            saved_count += 1
            print(f"已保存: {output_path}")
        
        frame_count += 1
    
    cap.release()
    print(f"完成! 共保存了 {saved_count} 张图片到 {output_folder}")

if __name__ == "__main__":
    # 设置命令行参数
    parser = argparse.ArgumentParser(description='从视频中提取每秒一帧的图片')
    parser.add_argument('video_path', help='输入视频文件路径')
    parser.add_argument('output_folder', help='输出图片的文件夹路径')
    
    args = parser.parse_args()
    
    # 调用函数
    extract_frames_per_second(args.video_path, args.output_folder)