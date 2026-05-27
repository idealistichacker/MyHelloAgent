from serpapi import SerpApiClient
import os
import json # 别忘了导入 json 模块
import re

def search(query: str) -> str:
    """
    一个基于SerpApi的实战网页搜索引擎工具。
    它会智能地解析搜索结果，优先返回直接答案或知识图谱信息。
    """
    print(f"🔍 正在执行 [SerpApi] 网页搜索: {query}")
    try:
        api_key = os.getenv("SERPAPI_API_KEY") # 记得 import os！
        if not api_key:
            return "错误:SERPAPI_API_KEY 未在 .env 文件中配置。"

        params = {
            "engine": "google",   # 使用谷歌引擎
            "q": query,           # 搜索关键词
            "api_key": api_key,   # 鉴权密钥
            "gl": "cn",           # 地理位置限定在中国 (Geolocation)
            "hl": "zh-cn",        # 界面语言设为简体中文 (Host Language)
        }
        
        client = SerpApiClient(params)
        results = client.get_dict()
        # --- 保存为 .md 文档的逻辑 ---
        # 兼容文件名中不允许出现的特殊字符
        safe_q = re.sub(r'[\\/:*?"<>|]', "", query)[:10]
        filename = f"{safe_q}_search_results.md"
        try:
            with open(filename, "w", encoding="utf-8") as f:
                # 1. 写入一个标题
                f.write(f"# 搜索结果调试文档\n\n")
                f.write(f"此次搜索的关键词是: `{query}`\n\n")
                
                # 2. 将字典转为漂亮的 JSON 字符串
                # indent=4 指定缩进，ensure_ascii=False 确保中文正常显示
                json_str = json.dumps(results, indent=4, ensure_ascii=False)
                
                # 3. 用 Markdown 代码块包裹
                f.write("## 原始数据 (JSON)\n\n")
                f.write("```json\n")
                f.write(json_str)
                f.write("\n```\n")
                
            print(f"✅ 调试信息已成功保存至: {filename}")
        except Exception as e:
            print(f"❌ 保存文件时出错: {e}")
        
        # 智能解析:优先寻找最直接的答案
        if "answer_box_list" in results:
            return "\n".join(results["answer_box_list"])
        if "answer_box" in results and "answer" in results["answer_box"]:
            return results["answer_box"]["answer"]
        if "knowledge_graph" in results and "description" in results["knowledge_graph"]:
            return results["knowledge_graph"]["description"]
        if "organic_results" in results and results["organic_results"]:
            # 如果没有直接答案，则返回前三个有机结果的摘要
            snippets = [
                f"[{i+1}] {res.get('title', '')}\n{res.get('snippet', '')}"
                for i, res in enumerate(results["organic_results"][:3])
            ]
            return "\n\n".join(snippets)
        
        return f"对不起，没有找到关于 '{query}' 的信息。"

    except Exception as e:
        return f"搜索时发生错误: {e}"
