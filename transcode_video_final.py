# transcode_video.py
import subprocess
import shutil
import os
import sys
import argparse
def check_ffmpeg():
    """检查 ffmpeg 是否已安装并存在于系统路径中"""
    if shutil.which("ffmpeg") is None:
        print("错误：找不到 ffmpeg。")
        print("请确保 ffmpeg 已安装并已将其路径添加到系统环境变量中。")
        print("下载地址: https://ffmpeg.org/download.html")
        sys.exit(1)

def transcode_video(input_path, output_path):
    """
    使用 ffmpeg 将视频裁切（缩放）并转码。

    参数:
    - input_path (str): 输入视频文件的路径。
    - output_path (str): 输出视频文件的路径。
    """
    if not os.path.exists(input_path):
        print(f"错误：输入文件不存在: {input_path}")
        sys.exit(1)

    print(f"开始转码: {input_path}")
    print("目标格式: 720P (1280x720), 24fps, 1Kbps 视频码率")
    print("-" * 30)

    # 构建 ffmpeg 命令
    # -i: 指定输入文件
    # -vf "scale=1280:720": 视频滤镜，将视频分辨率缩放到 1280x720。
    # -r 24: 设置帧率为 24 fps。
    # -b:v 1k: 设置视频的目标码率为 1 Kilobits per second。这是一个极低的值。
    #    -> !!! 警告: 1k 码率会导致画质严重受损。
    #    -> !!! 建议值: 使用 '1000k' (1Mbps) 或 '2000k' (2Mbps) 以获得更好的画质。
    # -c:a aac: 指定音频编码器为 aac (一种常见的选择)。
    # -b:a 128k: 设置音频码率为 128kbps (一个合理的默认值)。
    # -y: 如果输出文件已存在，则自动覆盖。
    command = [
        'ffmpeg',
        '-i', input_path,
        '-vf', 'scale=1280:720',
        '-r', '24',
        '-b:v', '1k',  # 要求的 1Kbps 码率
        # 如果需要更合理的画质，请注释掉上面一行，并取消下面一行的注释
        # '-b:v', '1000k', # 这是一个更合理的 1Mbps 码率
        '-c:a', 'aac',
        '-b:a', '128k',
        '-y',
        output_path
    ]

    try:
        # 使用 subprocess.run 执行命令
        # check=True 会在 ffmpeg 返回错误码时抛出异常
        # capture_output=True 和 text=True 会捕获 ffmpeg 的输出信息，方便调试
        result = subprocess.run(
            command,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print("转码成功！")
        print(f"输出文件已保存至: {output_path}")

    except subprocess.CalledProcessError as e:
        print("ffmpeg 转码过程中发生错误。")
        print("-" * 30)
        print("FFmpeg 错误信息:")
        # 打印 ffmpeg 返回的错误详情
        print(e.stderr)
        sys.exit(1)
    except FileNotFoundError:
        # 这个异常理论上会被 check_ffmpeg() 捕获，但作为双重保险
        check_ffmpeg()


if __name__ == "__main__":
    # 脚本入口
    # check_ffmpeg()

    parser = argparse.ArgumentParser(
        description="使用 FFmpeg 将视频转码为 720P, 24fps, 1Kbps。",
        epilog="示例: python transcode_video.py my_video.mp4 processed_video.mp4"
    )
    parser.add_argument("--input_file", help="要处理的输入视频文件路径",default= '/amax/2020/hx2024/labtask/yolov10/video_sb/1/GUI.mp4')
    parser.add_argument("--output_file", help="处理后输出的视频文件路径",default= '/amax/2020/hx2024/labtask/yolov10/useful/GUI.mp4')

    args = parser.parse_args()

    transcode_video(args.input_file, args.output_file)