import json

def get_suggestion_txt(json_path):
    from openai import OpenAI
    client = OpenAI(api_key="sk-8ab669d24e0c47fd977eed2817126a50", base_url="https://api.deepseek.com")
    with open(json_path, 'r', encoding='utf-8') as file:
        json_data = json.load(file)
    response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "更具这堂课的情况给出建议，输出一句话， 其他的都不要输出"},
        {"role": "user", "content": f"请分析以下 JSON 数据：{json.dumps(json_data, ensure_ascii=False, indent=4)}"},
    ],
    stream=False
    )
    return response.choices[0].message.content

if __name__ == '__main__':
    json_path = '/amax/2020/hx2024/labtask/yolov10/useful/test_output/IP监控点5_414教室_414教室_20210114210052_20210114212903_2153798/backend_file/backend.json'
    suggestion = get_suggestion_txt(json_path)
    print(suggestion)