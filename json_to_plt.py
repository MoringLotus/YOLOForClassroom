import sys
import matplotlib.pyplot as plt
import json
import re

# 中文支持
plt.rcParams['font.sans-serif'] = ['SimHei']

if len(sys.argv) > 1:
    root = sys.argv[1]
else:
    root = './teaching_stats_5_per5min.json'

def extract_end_minute(text):
    match = re.search(r'第\s*\d+\s*至\s*(\d+)\s*分钟', text)
    if match:
        return int(match.group(1))
    return None

def normalize(data):
    total = sum(data)
    if total > 0:
        return [x / total for x in data]
    return data

def sum_teaching_behaviors(data):
    keys = ["blackboardwriting", "demonstrating", "teaching", "standing", "analyzing"]
    result = [0] * len(keys)
    for item in data:
        behaviors = item.get("教学行为", {})
        for i, key in enumerate(keys):
            result[i] += behaviors.get(key, 0)
    result = normalize(result) 
    return result

def sum_device_usage(data):
    keys = ["黑板","多媒体","电脑","教材"]
    result = [0] * len(keys)
    interactive_total = 0
    for item in data:
        devices = item.get("教学资源使用情况", {})
        for i, key in enumerate(keys):
            result[i] += devices.get(key, 0)
    result = normalize(result)
    return result

def get_final_plot(root, output_path):
    with open(root, 'r',encoding='utf-8') as f:
        data = json.load(f)

    时间 = []
    抬头率 = []
    互动提示 = []
    课堂专注度 = []
    互动均衡率 = []
    师生问答频率 = []
    教学行为分配 = sum_teaching_behaviors(data)
    设备使用 = sum_device_usage(data)

    for item in data:
        if "时间" in item:
            时间.append(extract_end_minute(item["时间"]))
        if "抬头率" in item:
            抬头率.append(item["抬头率"])
        if "互动提示" in item:
            互动提示.append(item["互动提示"])
        if "课堂专注度" in item:
            课堂专注度.append(item["课堂专注度"])
        if "互动均衡率" in item:
            互动均衡率.append(item["互动均衡率"])
        if "师生问答频率" in item:
            师生问答频率.append(item["师生问答频率"])

    fig, axs = plt.subplots(2, 4, figsize=(15, 10))
    axes = axs.flatten()

    # | 教 | 教学时间分配分析 | 课堂互动频率分析 | 师生问答频率分析 | 教学资源使用情况 |
    # | 学 | 抬头率 | 互动提示 | 课堂专注度 |

    axes[0].bar(range(len(教学行为分配)), 教学行为分配, color="brown")
    axes[0].set_title("教学行为分配")
    axes[0].set_xlabel("教学行为")
    axes[0].set_ylabel("占比")
    axes[0].set_xticks(range(len(教学行为分配)))
    axes[0].set_xticklabels(["黑板书写", "示范", "讲解", "站立", "分析"])
    axes[0].grid(True)
    axes[0].set_axisbelow(True)
    axes[0].set_ylim(0, 1)

    axes[1].bar(range(len(设备使用)), 设备使用, color="#2e8b57")
    axes[1].set_title("教学资源使用情况")
    axes[1].set_xlabel("教学资源")
    axes[1].set_xticks(range(len(设备使用)))
    axes[1].set_xticklabels(["黑板","多媒体","电脑","教材"])
    axes[1].grid(True)
    axes[1].set_axisbelow(True)
    axes[1].set_ylim(0, 1)

    plot_configs = [
        (2, "课堂互动频率分析", "互动频率", 互动均衡率, "blue"), #
        (3, "师生问答频率分析", "师生问答频率", 师生问答频率, "green"),
        (4, "抬头率分析", "抬头率", 抬头率, "red"),
        (5, "互动提示分析", "互动提示", 互动提示, "orange"), #
        (6, "课堂专注度分析", "课堂专注度", 课堂专注度, "purple")
    ]

    for idx, title, ylabel, ydata, color in plot_configs:
        axes[idx].grid(True)
        axes[idx].plot(时间, ydata, marker='o', color=color)
        axes[idx].set_title(title)
        axes[idx].set_xlabel("时间 (分钟)")
        axes[idx].set_ylabel(ylabel)

    fig.delaxes(axes[7])

    # 增加子图之间的间隔
    fig.subplots_adjust(hspace=0.5, wspace=0.5)




    import os
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    plt.savefig(output_path + '/teaching_stats_plot.png', dpi=300)

    plt.show()