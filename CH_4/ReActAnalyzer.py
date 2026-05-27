import os
import re
from datetime import datetime
from ReActAgent import ReActAgent
from HelloAgentsLLMImple import HelloAgentsLLM
from tools.ToolExecutor import ToolExecutor
from tools.serach import search

class AnalyzerAgent(ReActAgent):
    """
    通过继承 ReActAgent，我们重写 run 方法来拦截并记录每一步的数据变化。
    这个类专门用于生成 Markdown 格式的执行追踪报告。
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.md_content = []  # 用于存储将要写入 md 的内容

    def _log_md(self, title: str, content: str, lang: str = "text"):
        """辅助方法：向记录列表中添加一段带格式的 Markdown 内容"""
        self.md_content.append(f"### {title}\n")
        # 确保内容是字符串类型
        content_str = str(content)
        self.md_content.append(f"```{lang}\n{content_str}\n```\n")

    def run(self, question: str):
        # 0. 初始化追踪日志
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.md_content = [f"# ReAct Agent 执行追踪报告 ({timestamp})\n"]
        self._log_md("1. 用户初始输入 (Question)", question)
        
        self.history = []
        current_step = 0
        final_answer = None

        while current_step < self.max_steps:
            current_step += 1
            self.md_content.append(f"## --- 第 {current_step} 步 ---\n")

            # 1. 记录格式化后的 Prompt
            tools_desc = self.tool_executor.getAvailableTools()
            history_str = "\n".join(self.history)
            prompt = self.REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )
            self._log_md("2. 组装后的完整 Prompt (发送给 LLM)", prompt, "markdown")

            # 2. 调用大模型并记录原始响应
            print(f"🔄 正在运行步骤 {current_step}...")
            messages = [{"role": "user", "content": prompt}]
            response_text = self.llm_client.think(messages=messages)
            
            if not response_text:
                self._log_md("3. LLM 原始响应", "错误：未获取到响应")
                break
                
            self._log_md("3. LLM 原始文本响应 (Response)", response_text)

            # 3. 记录正则解析过程
            thought, action = self._parse_output(response_text)
            self._log_md("4. 正则提取: Thought", thought)
            self._log_md("4. 正则提取: Action", action)

            if not action:
                self.md_content.append("> ⚠️ 警告：未解析出有效的 Action。\n")
                break

            # 4. 判断是否结束
            if action.startswith("Finish"):
                match = re.match(r"Finish\[(.*)\]", action, re.DOTALL)
                if match:
                    final_answer = match.group(1)
                    self._log_md("5. 判断: 解析出最终答案 (Finish)", final_answer)
                break

            # 5. 解析并记录工具执行
            tool_name, tool_input = self._parse_action(action)
            self._log_md("5. 工具解析结果", f"Tool Name: {tool_name}\nTool Input: {tool_input}")
            
            if tool_name and tool_input:
                print("Debug", "啊啊啊啊啊啊，我死了", tool_name, "啊啊啊啊啊我活了", tool_input)
                tool_function = self.tool_executor.getTool(tool_name)
                if tool_function:
                    observation = tool_function(tool_input)
                    self._log_md("6. 工具执行结果 (Observation)", observation)
                else:
                    observation = f"错误:未找到名为 '{tool_name}' 的工具。"
                    self._log_md("6. 工具执行失败", observation)
            else:
                observation = "无效的工具调用格式"

            # 6. 更新历史记录日志
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")
            #注意这里的"\n"
            self._log_md("7. 更新后的历史记录 (History 累加)", "\n".join(self.history))
            
        # 循环结束，执行保存操作
        self._save_report(question)
        return final_answer

    def _save_report(self, question: str):
        # 兼容文件名中不允许出现的特殊字符
        safe_q = re.sub(r'[\\/:*?"<>|]', "", question)[:10] 
        filename = f"Trace_{safe_q}.md"
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write("".join(self.md_content))
        print(f"\n✅ 追踪报告已保存至: {filename}")
        
    # 为了防止子类找不到常量，我们需要把原来的全局常量挂到子类或直接重新读取
    @property
    def REACT_PROMPT_TEMPLATE(self):
        from ReActAgent import REACT_PROMPT_TEMPLATE as tpl
        return tpl


if __name__ == '__main__':
    # 初始化组件
    llm = HelloAgentsLLM()
    tool_executor = ToolExecutor()
    search_desc = "一个网页搜索引擎。当你需要回答关于时事、事实以及在你的知识库中找不到的信息时，应使用此工具。"
    tool_executor.registerTool("Search", search_desc, search)
    
    # 使用我们增强版的追踪 Agent
    agent = AnalyzerAgent(llm_client=llm, tool_executor=tool_executor)
    
    # 提问时刻
    question = input("什么都可以问我噢🥰 (将生成追踪报告): ")
    agent.run(question)