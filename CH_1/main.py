import os
import re
from dotenv import load_dotenv

# 从我们拆分的模块中导入工具和大脑接口
from tools import available_tools
from llm_client import OpenAICompatibleClient

# 加载 .env 文件中的环境变量
load_dotenv()

# --- 1. 指令模板 (System Prompt) ---
AGENT_SYSTEM_PROMPT = """
你是一个智能旅行助手。你的任务是分析用户的请求，并使用可用工具一步步地解决问题。

# 可用工具:
- `get_weather(city: str)`: 查询指定城市的实时天气。
- `get_attraction(city: str, weather: str)`: 根据城市和天气搜索推荐的旅游景点。

# 输出格式要求:
你的每次回复必须严格遵循以下格式，包含一对Thought和Action：

Thought: [你的思考过程和下一步计划]
Action: [你要执行的具体行动]

Action的格式必须是以下之一：
1. 调用工具：function_name(arg_name="arg_value")
2. 结束任务：Finish[最终答案]

# 重要提示:
- 每次只输出一对Thought-Action
- Action必须在同一行，不要换行
- 当收集到足够信息可以回答用户问题时，必须使用 Action: Finish[最终答案] 格式结束

请开始吧！
"""

def main():
    # --- 2. 实例化 LLM 客户端 ---
    llm = OpenAICompatibleClient(
        model=os.getenv("OPENAI_MODEL_ID"),
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL")
    )

    # --- 3. 初始化任务 ---
    user_prompt = "你好，请帮我查询一下今天青岛的天气，然后根据天气推荐一个合适的旅游景点。"
    prompt_history = [f"用户请求: {user_prompt}"]
    print(f"\n👤 用户输入: {user_prompt}\n" + "="*40)

    # --- 4. 运行 ReAct 核心主循环 ---
    for i in range(5): 
        print(f"\n--- 🔄 循环 {i+1} ---")
        
        full_prompt = "\n".join(prompt_history)
        print("Debug: 每轮的prompt_history是", prompt_history, "="*40, "\n")
        print("Debug: 每轮的full_prompt是", full_prompt, "="*40, "\n")
        llm_output = llm.generate(full_prompt, system_prompt=AGENT_SYSTEM_PROMPT)
        
        # 截断多余输出，防止模型不听话
        match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)', llm_output, re.DOTALL)
        if match:
            truncated = match.group(1).strip()
            if truncated != llm_output.strip():
                llm_output = truncated
                print("⚠️ [系统] 已截断多余的 Thought-Action 对")
                
        print(f"\n🧠 模型输出:\n{llm_output}\n")
        prompt_history.append(llm_output)
        
        # 解析 Action
        action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
        if not action_match:
            observation = "错误: 未能解析到 Action 字段。请确保你的回复严格遵循 'Thought: ... Action: ...' 的格式。"
            observation_str = f"Observation: {observation}"
            print(f"👀 {observation_str}\n" + "="*40)
            prompt_history.append(observation_str)
            continue
            
        action_str = action_match.group(1).strip()
        print("Debug: 第一次解析的action_str是: ", action_str)

        # 检查是否完成任务
        if action_str.startswith("Finish"):
            final_answer_match = re.match(r"Finish\[(.*)\]", action_str)
            if final_answer_match:
                print(f"🎉 任务完成，最终答案: {final_answer_match.group(1)}")
            else:
                print(f"🎉 任务完成，但解析最终答案格式出错，原始返回: {action_str}")
            break
        
        # 解析工具调用
        try:
            tool_name = re.search(r"(\w+)\(", action_str).group(1)
            args_str = re.search(r"\((.*)\)", action_str).group(1)
            # 使用正则表达式提取参数字典
            kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_str))

            if tool_name in available_tools:
                print(f"🛠️ [系统] 正在执行工具: {tool_name}，参数: {kwargs}")
                observation = available_tools[tool_name](**kwargs)
            else:
                observation = f"错误:未定义的工具 '{tool_name}'"
        except AttributeError:
             observation = "错误:工具调用格式不正确，应该类似 tool_name(arg_name=\"value\")"

        # 记录观察结果并喂给下一轮
        observation_str = f"Observation: {observation}"
        print(f"👀 {observation_str}\n" + "="*40)
        prompt_history.append(observation_str)

if __name__ == "__main__":
    main()