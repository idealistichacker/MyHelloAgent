# my_main.py
from dotenv import load_dotenv
from my_llm import MyLLM # 注意:这里导入我们自己的类

# 加载环境变量
load_dotenv()

# 实例化我们重写的客户端，并指定provider
llm = MyLLM(provider="siliconflow") 

# 准备消息
messages = [{"role": "user", "content": "python conda 如何导出当前的环境安装了哪些包？"}]

# 发起调用，think等方法都已从父类继承但是有bug，已重写
response_stream = llm.think(messages)
print("妈妈妈妈", response_stream)

# 打印响应
print("SILICONFLOW Response:")
for chunk in response_stream:
    # chunk在my_llm库中已经打印过一遍，这里只需要pass即可
    # print(chunk, end="", flush=True)
    pass
