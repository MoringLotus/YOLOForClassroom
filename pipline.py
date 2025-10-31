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
def processing_video(video_path, output_path):
    # base_path = os.path.dirname(output_path)
    # video_name = os.path.basename(video_path)
    # transcode_video(video_path, output_path)
    
    extract_frames_per_second(video_path, output_path + '/frames')
    getFinalResultDir(output_path + '/frames', output_path)
    generate_json_file(output_path + '/result_json', output_path + '/class_info_json')
    get_final_plot(output_path + '/class_info_json' +'/teaching_stats_per5min.json', output_path + '/front_image')
    generate_evalute_file(output_path + '/class_info_json' +'/teaching_stats_per5min.json', output_path + '/evaluation_json')
    evalution_text = get_evalution_txt(output_path + '/class_info_json' +'/teaching_stats_per5min.json')
    trans_to_backend(output_path + '/class_info_json' +'/teaching_stats_per5min.json', "test", output_path + '/backend_file/')
def test():
    processing_video("/amax/2020/hx2024/labtask/yolov10/useful/stream4-0316_智慧课堂-20220316162036_20220316170755_2838.mp4", "/amax/2020/hx2024/labtask/yolov10/useful/stream4-0316_智慧课堂-20220316162036_20220316170755_2838")

if __name__ == '__main__':
    test()