# engine.py
"""
ELIZA 核心匹配与推理引擎
"""
import re
import random
from config import RULES, PRONOUN_SWAP

class ELIZAEngine:
    def __init__(self):
        # 载入外部配置
        self.rules = RULES
        self.pronoun_swap = PRONOUN_SWAP

    def _swap_pronouns(self, phrase: str) -> str:
        """
        ⚡ 核心步骤：代词转换
        将捕获到的捕获组文本中的第一/第二人称进行安全翻转
        """
        if not phrase:
            return ""
        words = phrase.lower().split()
        swapped_words = [self.pronoun_swap.get(word, word) for word in words]
        return " ".join(swapped_words)

    def generate_response(self, user_input: str) -> str:
        """
        🚀 核心状态机循环：
        1. 遍历正则规则
        2. 捕获匹配槽位
        3. 代词转换
        4. 重组生成文本
        """
        for pattern, responses in self.rules.items():
            match = re.search(pattern, user_input, re.IGNORECASE)
            if match:
                # 如果存在正则捕获组 (.*)，提取其内容；否则为空
                captured_group = match.group(1) if match.groups() else ''
                
                # 执行代词转换，例如 "my project" -> "your project"
                swapped_group = self._swap_pronouns(captured_group)
                
                # 随机挑选当前规则下的一个应答模板，并将转换后的文本填充进去
                chosen_template = random.choice(responses)
                return chosen_template.format(swapped_group)
                
        # 理论上由于有 '.*' 兜底，不会走到这里，但出于严谨性保留安全返回
        return "Please tell me more."