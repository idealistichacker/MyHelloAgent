"""
AutoGen 软件开发团队协作案例（日志跟踪与全链路输出版）
"""

import os
import asyncio
from typing import List, Dict, Any, cast
from dotenv import load_dotenv
import json
from datetime import datetime

# 加载环境变量
load_dotenv(override=True)

# 先测试一个版本，使用 OpenAI 客户端
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.ui import Console

# ==================== LLM 终端到终端日志追踪 ====================
TRACE_LOG_FILE = "llm_trace_log.md"

# 初始化日志文件
with open(TRACE_LOG_FILE, "w", encoding="utf-8") as f:
    f.write("# AutoGen 全链路 LLM 执行与处理追踪日志\n\n")
    f.write("该文件记录了系统任务在每个Agent间的流转、向底层的原始发包，以及最终接收后的报文，便于端到端对照。\n\n")

# 1. 挂钩底层：收集发送至 LLM 的 Raw Inputs 和 Raw Outputs
original_create = OpenAIChatCompletionClient.create

async def patched_create(self, messages, **kwargs):
    call_time = datetime.now().strftime("%H:%M:%S")
    
    # 提取模型最终收到的参数配置
    extra_info = {
        "json_output": kwargs.get("json_output", False),
        "tool_choice": kwargs.get("tool_choice", "auto"),
        "tools_count": len(kwargs.get("tools", []))
    }
    
    messages_dicts = []
    for msg in messages:
        if hasattr(msg, "model_dump_json"):
            messages_dicts.append(json.loads(msg.model_dump_json()))
        else:
            messages_dicts.append(str(msg))

    try:
        with open(TRACE_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"### [底端请求 📥] 原始向大模型发包 (Time: {call_time})\n\n")
            f.write("```json\n")
            f.write(json.dumps({"parameters": extra_info, "messages": messages_dicts}, ensure_ascii=False, indent=2))
            f.write("\n```\n\n")
    except Exception as e:
        pass

    # 实际调用并等待结果
    response = await original_create(self, messages, **kwargs)

    try:
        with open(TRACE_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"### [底层接收 📤] 模型原始响应载荷 (Time: {datetime.now().strftime('%H:%M:%S')})\n\n")
            f.write("```json\n")
            if hasattr(response, "model_dump_json"):
                f.write(json.dumps(json.loads(response.model_dump_json()), ensure_ascii=False, indent=2))
            else:
                f.write(str(response))
            f.write("\n```\n\n---\n\n")
    except Exception as e:
        pass

    return response

OpenAIChatCompletionClient.create = patched_create

# 2. 挂钩上层 Agent 处理层：收集高层输入流程和结果
original_on_messages = AssistantAgent.on_messages

async def patched_on_messages(self, messages, cancellation_token):
    call_time = datetime.now().strftime("%H:%M:%S")
    agent_name = getattr(self, "name", "UnknownAgent")
    
    try:
        with open(TRACE_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"## 🤖 Agent [{agent_name}] 处理轮次起步 ({call_time})\n\n")
            f.write(f"**处理过程输入 (Incoming Messages)**：\n")
            for msg in messages:
                # 记录到达的包装消息 (便于对比底层请求里的不同处理阶段)
                content = getattr(msg, "content", str(msg))
                # 控制字数避免极其冗长
                preview = content[:200].replace("\n", " ") + ("..." if len(content) > 200 else "")
                f.write(f"- 从 `{getattr(msg, 'source', 'Unknown')}` 来的消息 -> Preview: {preview}\n")
            f.write("\n")
    except Exception:
        pass
        
    # 调用底层封装（此环节内会触发上方的 patched_create）
    result = await original_on_messages(self, messages, cancellation_token)
    
    try:
        with open(TRACE_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"**处理过程输出 (Agent Processed Final Msg)**：\n")
            content = getattr(result.chat_message, "content", str(result))
            f.write(f"> {content[:500]}...\n\n")
            f.write("---\n")
    except Exception:
        pass

    return result

AssistantAgent.on_messages = patched_on_messages
# ===============================================================

def create_openai_model_client():
    """创建 OpenAI 模型客户端用于测试"""
    return OpenAIChatCompletionClient(
        model=os.getenv("LLM_MODEL_ID", "Qwen/Qwen3.6-27B"),
        api_key=os.getenv("LLM_API_KEY"),
        base_url=os.getenv("LLM_BASE_URL", "https://api.siliconflow.cn/v1"),
        model_info={
            "function_calling": True,       
            "max_tokens": 8192,             
            "context_length": 262144,       
            "vision": True,                 
            "json_output": True,            
            "structured_output": True,      
            "family": "qwen",               
        }
    )

def create_product_manager(model_client):
    """创建产品经理智能体"""
    system_message = """你是一位经验丰富的产品经理，专门负责软件产品的需求分析和项目规划。
当接到开发任务时，请按结构进行分析然后最后说："请工程师开始实现"。"""
    return AssistantAgent(name="ProductManager", model_client=model_client, system_message=system_message)

def create_engineer(model_client):
    """创建软件工程师智能体"""
    system_message = """你是一位资深的软件工程师，擅长 Python 开发和 Web 应用构建。
根据需求，提供完整的可运行代码，并在完成后说"请代码审查员检查"。"""
    return AssistantAgent(name="Engineer", model_client=model_client, system_message=system_message)

def create_code_reviewer(model_client):
    """创建代码审查员智能体"""
    system_message = """你是一位经验丰富的代码审查专家，请认真检查代码规范和找出问题。
请提供具体的审查意见，完成后说"代码审查完成"并且最后请务必追加回复： TERMINATE"""  # 直接由 reviewer 终结轮次
    return AssistantAgent(name="CodeReviewer", model_client=model_client, system_message=system_message)

async def run_software_development_team():
    """运行软件开发团队协作"""
    print("🔧 正在初始化模型客户端与团队...")
    model_client = create_openai_model_client()
    
    product_manager = create_product_manager(model_client)
    engineer = create_engineer(model_client)
    code_reviewer = create_code_reviewer(model_client)
    
    # 终止条件，只要出现了 TERMINATE 即可
    termination = TextMentionTermination("TERMINATE")
    
    # 移除 UserProxyAgent 的交互等待，使用轮询只流转机器人团队或模拟自动化环境
    team_chat = RoundRobinGroupChat(
        participants=[product_manager, engineer, code_reviewer],
        termination_condition=termination,
        max_turns=3,  # 控制只流转 3 次即可完成 PM->ENG->REV 的单程
    )
    
    task = """我们需要开发一个比特币价格显示应用，具体要求如下：
- 使用 Streamlit 提供 Web 界面，显示实时 BTC_USD 价格
- 提供界面刷新按钮和简单的异常处理逻辑。请团队协作实现。"""
    
    print("🚀 启动 AutoGen 自动协作轮次...")
    # 使用 Console 来显示对话过程
    result = await Console(team_chat.run_stream(task=task))
    
    print("\n✅ 团队协作由于找到终止条件（或者经过最大轮次）安全退出！")
    return result

if __name__ == "__main__":
    try:
        result = asyncio.run(run_software_development_team())
        print(f"\n📋 任务完成状态：{'成功' if result else '失败'}。")
        print("\n📝 详细记录可以查看：llm_trace_log.md 文件。")
    except Exception as e:
        print(f"❌ 运行错误：{e}")
        import traceback
        traceback.print_exc()



