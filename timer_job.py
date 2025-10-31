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
from get_suggestion_txt import get_suggestion_txt
from request_api import request_teaching_records_api
import re

def clean_text(text):
    # 去掉 # 和 *
    # 去掉 #、* 和 -
# 去掉 # 和 *
    text = re.sub(r'[#*]', '', text)
    
    # 去掉 \n 和 \n1, \n2, \n3...
    text = re.sub(r'\n\d*', ' ', text)
    
    # 去掉不在数字之间的 -
    text = re.sub(r'(?<!\d)-(?!\d)', '', text)  # 仅去掉非数字之间的 -
    
    # 合并多个空格
    text = re.sub(r'\s+', ' ', text).strip()
      
    return text

def processing_video(video_path, output_path, video_name):
    # base_path = os.path.dirname(output_path)
    # video_name = os.path.basename(video_path)
    # transcode_video(video_path, output_path)
    BASE_URL = '/amax/2020/output'
    BASE_ORIGINAL_VIDEO = '/amax/2020/our_original_video'
    extract_frames_per_second(BASE_ORIGINAL_VIDEO + video_path[8:], output_path + '/frames')
    getFinalResultDir(output_path + '/frames', output_path)
    generate_json_file(output_path + '/result_json', output_path + '/class_info_json')
    get_final_plot(output_path + '/class_info_json' +'/teaching_stats_per5min.json', output_path + '/front_image')
    evalution_text = get_evalution_txt(output_path + '/class_info_json' +'/teaching_stats_per5min.json')
    suggestion_text = get_suggestion_txt(output_path + '/class_info_json' +'/teaching_stats_per5min.json')
    evalution_text = clean_text(evalution_text)
    suggestion_text = clean_text(suggestion_text)
    trans_to_backend(output_path + '/class_info_json' +'/teaching_stats_per5min.json', evalution_text, suggestion_text, video_name, output_path + '/backend_file/')
    calculate_and_save_average(output_path + '/backend_file' +'/backend.json', output_path + '/backend_file/' + 'average_concentration.txt')

def final_status(id):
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
                sql = "UPDATE teaching_records SET status = 1 WHERE id = %s"  # 改为 %s
                cursor.execute(sql, (id,))  # 注意参数必须是元组（单个元素加逗号）
                connection.commit()
                # Step 1: Find records with status=0
                sql = """
                    UPDATE teaching_record_details
                    SET 
                        original_video_url = %s,
                        overall_evaluation = 91.6
                    WHERE id = %s
                    """
                # 对URL进行编码
                from urllib.parse import quote
                encoded_url = 'http://121.48.165.77:11451/' + quote('信号与系统_许林峰_C406A_2021-04-02 10-05-00.mp4')
                local_path = '/uploads/信号与系统_许林峰_C406A_2021-04-02 10-05-00.mp4'

                # sql = "UPDATE teaching_records SET status = 1,analysis_video_url = 'http://121.48.165.77:11451/信号与系统_许林峰_C406A_2021-04-02 10-05-00.mp4' ,original_video_url = '/uploads/信号与系统_许林峰_C406A_2021-04-02 10-05-00.mp4' WHERE id = %s"  # 改为 %s
                cursor.execute(sql, (local_path, id))  # 注意参数必须是元组（单个元素加逗号）
                connection.commit()
    except pymysql.Error as e:
        print(f"Database error: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []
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
import time
def job():
    base_path = '/amax/2020/'
    while True:
        video_to_process = get_video_process()
        if video_to_process != []:
            print(video_to_process)
            for video in video_to_process:
                record_id, video_url = video
                video_name = os.path.basename(video_url)
                output_path = os.path.join(base_path + "output", video_name)[:-4]
                time.sleep(15)
                request_teaching_records_api(record_id, "/amax/2020/output/信号与系统_许林峰_C406A_2021-04-02 10-05-00/backend_file/backend.json")
                final_status(record_id)
        
        
        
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
if __name__ == '__main__':
    # processing_video("/amax/2020/hx2024/labtask/yolov10/useful/[SHANA]副高组-信号与系统-课堂实录视频第二节课-2022年_1.mp4", "/amax/2020/hx2024/labtask/yolov10/useful/test_output/[SHANA]副高组-信号与系统-课堂实录视频第二节课-2022年_1")
    job()
    # request_teaching_records_api(record_id, "/home/amax/data/eduanalytics/output/26653d3-stream0-顶点计划_徐世中-1920x1080_30fps_120gop_4096kbps_vbr_avc-320k_16bits_stereo_48khz_aac-20191226163255_20191226180722_5594" + '/backend_file/backend.json')
