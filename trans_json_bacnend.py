import schedule
import time
import pymysql
from dbutils.pooled_db import PooledDB
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 数据库连接池配置
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "UestcKb438!@",
    "database": "your_db",
    "charset": "utf8mb4"
}

# 创建连接池（避免频繁创建连接）
pool = PooledDB(
    creator=pymysql,
    maxconnections=5,
    mincached=2,
    **DB_CONFIG
)

def get_db_connection():
    """从连接池获取数据库连接"""
    return pool.connection()

def daily_task():
    """每天固定时间执行的任务"""
    conn = None
    cursor = None
    try:
        # 获取数据库连接
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 执行SQL（示例：查询当天的记录数）
        sql = "SELECT COUNT(*) FROM your_table WHERE DATE(create_time) = %s"
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute(sql, (today,))
        count = cursor.fetchone()[0]
        
        logger.info(f"任务执行成功！今日记录数: {count}")
        
    except Exception as e:
        logger.error(f"任务执行失败: {e}")
    finally:
        # 确保释放资源
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# 设置每天14:30执行任务
schedule.every().day.at("14:30").do(daily_task)

if __name__ == "__main__":
    logger.info("定时任务启动...")
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次