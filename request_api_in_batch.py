import os
import pymysql
from pymysql.cursors import DictCursor
from request_api import request_teaching_records_api
class BatchFolderProcessor:
    def __init__(self):
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'UestcKb438!@',
            'database': 'eduanalytics',
            'cursorclass': DictCursor
        }

    def process_root_folder(self, root_folder):
        """处理根文件夹下的所有子文件夹"""
        print(f"开始扫描根文件夹: {root_folder}")
        
        for folder_name in os.listdir(root_folder):
            folder_path = os.path.join(root_folder, folder_name)
            json_path = folder_path + '/backend_file/backend.json'
            print("json path is " + json_path)
            if os.path.isdir(folder_path):
                self.process_single_folder(folder_name, json_path)

    def process_single_folder(self, folder_name, json_path):
        """处理单个子文件夹"""
        video_url = f"/uploads/{folder_name}.mp4"
        print(f"\n处理子文件夹: {folder_name} => 匹配URL: {video_url}")

        with pymysql.connect(**self.db_config) as conn:
            with conn.cursor() as cursor:
                # 查询匹配记录
                cursor.execute(
                    "SELECT record_id FROM teaching_record_details WHERE original_video_url = %s ", 
                    (video_url,)
                )
                record = cursor.fetchone()
                
                if not record:
                    print(f"⚠️ 未找到匹配记录: {video_url}")
                    return
                
                print(record['record_id'])
                request_teaching_records_api(record['record_id'], json_path)

if __name__ == "__main__":
    processor = BatchFolderProcessor()
    
    # 指定包含子文件夹的根目录路径
    ROOT_FOLDER = "/amax/2020/output"  # 请替换为实际路径
    
    # 开始批量处理
    processor.process_root_folder(ROOT_FOLDER)
    print("\n所有子文件夹处理完成！")