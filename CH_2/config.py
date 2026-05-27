# config.py
"""
ELIZA 聊天机器人的规则配置库
"""

# 定义规则库: 模式(正则表达式) -> 响应模板列表
# 优先级从上到下依次降低，最后的 '.*' 作为兜底规则
RULES = {
    r'I need (.*)': [
        "Why do you need {0}?",
        "Would it really help you to get {0}?",
        "Are you sure you need {0}?"
    ],
    r'Why don\'t you (.*)\?': [
        "Do you really think I don't {0}?",
        "Perhaps eventually I will {0}.",
        "Do you really want me to {0}?"
    ],
    r'Why can\'t I (.*)\?': [
        "Do you think you should be able to {0}?",
        "If you could {0}, what would you do?",
        "I don't know -- why can't you {0}?"
    ],
    r'I am (.*)': [
        "Did you come to me because you are {0}?",
        "How long have you been {0}?",
        "How do you feel about being {0}?"
    ],
    r'.* mother .*': [
        "Tell me more about your mother.",
        "What was your relationship with your mother like?",
        "How do you feel about your mother?"
    ],
    r'.* father .*': [
        "Tell me more about your father.",
        "How did your father make you feel?",
        "What has your father taught you?"
    ],
    r'.*': [
        "Please tell me more.",
        "Let's change focus a bit... Tell me about your family.",
        "Can you elaborate on that?"
    ]
}

# 定义代词转换规则（第一人称与第二人称互换）
PRONOUN_SWAP = {
    "i": "you", 
    "you": "i", 
    "me": "you", 
    "my": "your",
    "am": "are", 
    "are": "am", 
    "was": "were", 
    "i'd": "you would",
    "i've": "you have", 
    "i'll": "you will", 
    "yours": "mine",
    "mine": "yours",
    "your": "my"
}