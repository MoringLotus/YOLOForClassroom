import json

def get_evalution_txt(json_path):
    from openai import OpenAI
    client = OpenAI(api_key="sk-8ab669d24e0c47fd977eed2817126a50", base_url="https://api.deepseek.com")
    with open(json_path, 'r', encoding='utf-8') as file:
        json_data = json.load(file)
    response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "帮助我分析整个课堂的总体教学情况，一句话就行"},
        {"role": "user", "content": f"请分析以下 JSON 数据：{json.dumps(json_data, ensure_ascii=False, indent=4)}"},
    ],
    stream=False
    )
    return response.choices[0].message.content

if __name__ == '__main__':
    json_path = '/amax/2020/hx2024/labtask/yolov10/useful/test_output/IP监控点5_414教室_414教室_20210114210052_20210114212903_2153798/backend_file/backend.json'
    print(get_evalution_txt(json_path))