# my_llm.py
import os
from typing import Optional, Iterator
from openai import OpenAI
from hello_agents import HelloAgentsLLM
from hello_agents.core.exceptions import HelloAgentsException

class MyLLM(HelloAgentsLLM):
    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        provider: Optional[str] = "auto",
        **kwargs
    ):
        # 检查provider是否为我们想处理的'siliconflow'
        if provider == "siliconflow":
            print("正在使用自定义的 SILICONFLOW Provider")
            self.provider = "siliconflow"
            
            # 解析 siliconflow 的凭证
            self.api_key = api_key or os.getenv("SILICONFLOW_API_KEY")
            self.base_url = base_url or "https://api.siliconflow.cn/v1"
            
            # 验证凭证是否存在
            if not self.api_key:
                raise ValueError("SILICONFLOW API key not found. Please set SILICONFLOW_API_KEY environment variable.")

            # 设置默认模型和其他参数
            self.model = model or os.getenv("LLM_MODEL_ID") or "nex-agi/Nex-N2-Pro"
            self.temperature = kwargs.get('temperature', 0.7)
            self.max_tokens = kwargs.get('max_tokens')
            self.timeout = kwargs.get('timeout', 60)
            
            # 使用获取的参数创建OpenAI客户端实例
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url, timeout=self.timeout)

        else:
            # 如果不是 siliconflow, 则完全使用父类的原始逻辑来处理
            super().__init__(model=model, api_key=api_key, base_url=base_url, provider=provider, **kwargs)

    def think(self, messages: list[dict[str, str]], temperature: Optional[float] = None) -> Iterator[str]:
        """
        重写 think 方法，加入流式响应的 choices 空列表安全检查，防止 IndexError。
        """
        print(f"🧠 正在调用 {self.model} 模型...")
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature if temperature is not None else self.temperature,
                max_tokens=self.max_tokens,
                stream=True,
            )

            # 处理流式响应
            print("✅ 大语言模型响应成功:")
            for chunk in response:
                # 关键修复：部分服务商在流式结束时会返回包含 usage 的空 choices chunk，需要过滤以避免 IndexError
                if not chunk.choices:
                    continue
                content = chunk.choices[0].delta.content or ""
                if content:
                    print(content, end="", flush=True)
                    yield content
            print()  # 在流式输出结束后换行

        except Exception as e:
            print(f"❌ 调用LLM API时发生错误: {e}")
            raise HelloAgentsException(f"LLM调用失败: {str(e)}")