
import json

from client import client, MODEL
from tools.registry import TOOL_MAP
from tools.schemas import tools


def main():

    print("DeepSeek 技术问答助手已启动，输入 exit 退出。")

    messages = []

    while True:

        user_input = input("\n\n你：")

        if user_input.lower() == "exit":
            print("程序结束。")
            break

        messages.append({
            "role": "user",
            "content": user_input
        })

        try:

            # 最多执行 5 轮模型交互
            for _ in range(5):

                stream = client.chat.completions.create(
                    model=MODEL,
                    messages=messages,
                    tools=tools,
                    stream=True,
                    extra_body={
                        "thinking": {
                            "type": "disabled"
                        }
                    }
                )

                # 用于收集流式返回的数据
                content_parts = []
                tool_calls = {}

                print("\nDeepSeek：", end="", flush=True)

                # 接收流式数据
                for chunk in stream:

                    delta = chunk.choices[0].delta

                    # 收集普通文本
                    if delta.content:
                        print(delta.content, end="", flush=True)
                        content_parts.append(delta.content)

                    # 收集工具调用信息
                    if delta.tool_calls:

                        for tool_call in delta.tool_calls:

                            index = tool_call.index

                            if index not in tool_calls:
                                tool_calls[index] = {
                                    "id": "",
                                    "type": "function",
                                    "function": {
                                        "name": "",
                                        "arguments": ""
                                    }
                                }

                            current = tool_calls[index]

                            if tool_call.id:
                                current["id"] = tool_call.id

                            if tool_call.function.name:
                                current["function"]["name"] += (
                                    tool_call.function.name
                                )

                            if tool_call.function.arguments:
                                current["function"]["arguments"] += (
                                    tool_call.function.arguments
                                )

                print()

                # 整理本轮 AI 返回的文本
                answer = "".join(content_parts)

                # 如果本轮没有工具调用
                if not tool_calls:

                    messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    break

                # 保存 AI 的工具调用请求
                assistant_message = {
                    "role": "assistant",
                    "content": answer if answer else None,
                    "tool_calls": [
                        tool_calls[i] for i in sorted(tool_calls)
                    ]
                }

                messages.append(assistant_message)

                # 执行工具
                for tool_call in assistant_message["tool_calls"]:

                    name = tool_call["function"]["name"]

                    args = json.loads(
                        tool_call["function"]["arguments"]
                    )

                    print(f"\n[调用工具] {name}")
                    print(f"[工具参数] {args}")

                    if name not in TOOL_MAP:

                        result = "错误：不支持的工具"

                    else:

                        try:
                            result = TOOL_MAP[name](**args)

                        except Exception as e:
                            result = f"工具执行失败：{e}"

                    print(f"[工具结果] {result}")

                    # 把工具执行结果返回模型
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": str(result)
                    })

            else:
                print("\n工具调用次数达到上限，请重新提问。")

        except Exception as e:

            print(f"\n调用 API 出错：{e}")


if __name__ == "__main__":
    main()
