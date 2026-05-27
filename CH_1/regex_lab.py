# regex_lab.py
import re
import ast

def parse_robust_action(llm_output):
    print(f"📥 原始输入:\n{llm_output}\n")
    
    # 手段1: 使用非贪婪和先行断言截断多余输出
    # 假设大模型幻觉了，自己输出了 Observation
    clean_match = re.search(r'(Action:.*?)(?=\nObservation:|\Z)', llm_output, re.DOTALL)
    if clean_match:
        print(f"✂️  截断清理后: {clean_match.group(1)}")
    
    # 手段2: 强大的 Markdown 取出法则 (大模型经常犯这错)
    # 模拟大模型乱加 ```json 代码块
    messy_json = "这是一个参数:\n```json\n{\"city\": \"深圳\", \"code\": 518000}\n```\n希望你喜欢！"
    json_match = re.search(r"```(?:json)?(.*?)```", messy_json, re.DOTALL)
    if json_match:
        # 使用 strip() 洗掉前后的换行符
        print(f"📦 剥离出来的纯数据:\n{json_match.group(1).strip()}")

    # 手段3: 更加鲁棒的参数解析 (容忍单双引号、数字、布尔值混合)
    bad_args_str = "city='广州', temp=25, is_rainy=False"
    print("\n🛠️ 传统的正则可能失效，我们用更通用的分词：")
    
    # 用逗号切分，忽略前后空格
    args_pairs = [pair.strip() for pair in bad_args_str.split(',')]
    kwargs = {}
    for pair in args_pairs:
        k, v = pair.split('=', 1)
        # ast.literal_eval 能安全地把字符串 '25' 变成数字 25，'False' 变布尔值
        kwargs[k.strip()] = ast.literal_eval(v.strip())
    print(f"✅ 完美容错提取参数字典: {kwargs}")

if __name__ == "__main__":
    test_output = """Thought: 我要去深圳
Action: go_to(city="深圳")
Observation: 深圳好热
"""
    parse_robust_action(test_output)