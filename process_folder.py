from sing_pic_final  import getFinalResultDir
from transcode_video_final import transcode_video
from sing_video_load_json_final import generate_json_file
from split_frame import extract_frames_per_second
from json_to_plt import get_final_plot
import os
import schedule
import time
import pymysql
from pymysql.cursors import DictCursor
from trans_to_bachkend import trans_to_backend
from get_evalution_txt import get_evalution_txt
from calcute_score import calculate_and_save_average
def processing_video(video_path, output_path):
    # base_path = os.path.dirname(output_path)
    # video_name = os.path.basename(video_path)
    # transcode_video(video_path, output_path)
    
    extract_frames_per_second(video_path, output_path + '/frames')
    getFinalResultDir(output_path + '/frames', output_path)
    generate_json_file(output_path + '/result_json', output_path + '/class_info_json')
    get_final_plot(output_path + '/class_info_json' +'/teaching_stats_per5min.json', output_path + '/front_image')
    evalution_text = get_evalution_txt(output_path + '/class_info_json' +'/teaching_stats_per5min.json')
    trans_to_backend(output_path + '/class_info_json' +'/teaching_stats_per5min.json', "test", output_path + '/backend_file/')
    calculate_and_save_average(output_path + '/class_info_json' +'/teaching_stats_per5min.json', output_path + '/backend_file/' + 'average_concentration.txt')

def get_video_process():
    """
    Fetch unprocessed videos from database
    Returns list of tuples: (record_id, video_url)
    """
    try:
        # Connect to the database
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='UestcKb438!@',
            database='eduanalytics',
            cursorclass=DictCursor
        )
        
        videos_to_process = []
        
        with connection:
            with connection.cursor() as cursor:
                # Step 1: Find records with status=0
                sql = "SELECT id FROM teaching_records WHERE status = 0"
                cursor.execute(sql)
                records = cursor.fetchall()
                
                if not records:
                    print("No unprocessed videos found")
                    return []
                
                # Step 2: Get video URLs for each record
                for record in records:
                    record_id = record['id']
                    sql = """
                        SELECT original_video_url 
                        FROM teaching_record_details 
                        WHERE record_id = %s
                    """
                    cursor.execute(sql, (record_id,))
                    detail = cursor.fetchone()
                    
                    if detail and detail['original_video_url']:
                        videos_to_process.append((record_id, detail['original_video_url']))
                        print(f"Found video to process - Record ID: {record_id}, URL: {detail['original_video_url']}")
                    else:
                        print(f"No video URL found for record ID: {record_id}")
            
        return videos_to_process
    
    except pymysql.Error as e:
        print(f"Database error: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []

# get_video_process()

def job():
    base_path = '/home/amax/data/eduanalytics/'
    video_to_process = get_video_process()
    for video in video_to_process:
        record_id, video_url = video
        video_name = os.path.basename(video_url)
        output_path = os.path.join(base_path + "output", video_name)[:-4]
        if not os.path.exists(output_path):
            os.makedirs(output_path)
        print(output_path)
        processing_video(base_path + video_url, output_path)

        
        
# job()
# schedule.every().day.at("10:45").do(job)

# while True:
#     schedule.run_pending()
#     job()
# if __name__ == '__main__':
#     input_path = "/amax/2020/hx2024/labtask/yolov10/useful/test_input/stream0-英语_C406A-20210511105955_20210511115551_3355.mp4"
#     output_path = "/amax/2020/hx2024/labtask/yolov10/useful/test_output/" + os.path.basename(input_path)[:-4]
#     if not os.path.exists(output_path):
#         os.makedirs(output_path)
#     processing_video(input_path, output_path)
import os
from glob import glob

def process_all_videos(video_path, output_base_path):
    # 确保输出基目录存在
    os.makedirs(output_base_path, exist_ok=True)
    
    # 遍历视频路径下的所有MP4文件（可根据需要扩展其他格式）
    for video_file in glob(os.path.join(video_path, "*.mp4")):
        # 获取视频文件名（不带路径和扩展名）
        video_name = os.path.splitext(os.path.basename(video_file))[0]
        
        # 创建输出文件夹（去掉.mp4后缀）
        output_folder = os.path.join(output_base_path, video_name)
        os.makedirs(output_folder, exist_ok=True)
        
        # 处理视频并保存
        print(f"Processing: {video_file} -> {output_folder}")
        processing_video(video_file, output_folder)

if __name__ == "__main__":
    # 调用示例
    video_path = "/amax/2020/uploads"
    output_base_path = "/amax/2020/output_617"  # 所有视频的输出基目录
    process_all_videos(video_path, output_base_path)