# main.py
"""
ELIZA 运行入口文件
"""
from engine import ELIZAEngine

def main():
    # 实例化我们的天才引擎
    eliza = ELIZAEngine()
    
    print("====================================================")
    print("Therapist: Hello! How can I help you today?")
    print("(Type 'quit', 'exit', or 'bye' to end the session)")
    print("====================================================")
    
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nTherapist: Goodbye. Take care of yourself.")
            break

        # 退出条件检查
        if user_input.lower() in ["quit", "exit", "bye"]:
            print("Therapist: Goodbye. It was nice talking to you.")
            break
            
        if not user_input:
            print("Therapist: ...You seem quiet. Please tell me what's on your mind.")
            continue

        # 💡 天才少女的细节优化：清洗掉末尾的问号或句号，防止其污染代词转换机制
        cleaned_input = user_input.rstrip(".?!")

        # 驱动引擎获取回应
        response = eliza.generate_response(cleaned_input)
        print(f"Therapist: {response}")

if __name__ == '__main__':
    main()