
import json
from typing import Literal

from pydantic import BaseModel, ValidationError
from client import client, MODEL


# =========================
# 1. 定义数据结构
# =========================

class Task(BaseModel):
    task: str
    priority: Literal["low", "medium", "high"]
    reason: str


# =========================
# 2. 调用 DeepSeek
# =========================

def extract_task(user_input: str):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
你是一个任务提取助手。

请严格使用 JSON 格式输出。

必须包含以下三个字段：
- task: 任务内容，字符串
- priority: 优先级，只能是 low、medium、high
- reason: 判断优先级的原因，字符串

请按照以下 JSON 格式输出：

{
    "task": "完成Agent项目",
    "priority": "high",
    "reason": "用户明确要求高优先级"
}

不要输出 Markdown 代码块，不要输出额外解释。
"""
            },
            {
                "role": "user",
                "content": user_input
            }
        ],
        response_format={
            "type": "json_object"
        },
        extra_body={
            "thinking": {
                "type": "disabled"
            }
        }
    )

    # =========================
    # 3. 获取模型输出
    # =========================

    message = response.choices[0].message

    content = message.content

    if not content:
        raise ValueError("模型返回内容为空")

    if response.choices[0].finish_reason == "length":
        raise ValueError("模型输出被截断，请增加输出长度")

    print("\n模型原始输出：")
    print(content)

    # =========================
    # 4. JSON 解析
    # =========================

    data = json.loads(content)

    print("\nJSON 解析成功：")
    print(data)

    # =========================
    # 5. Pydantic 验证
    # =========================

    task = Task.model_validate(data)

    print("\nPydantic 验证成功：")
    print("任务：", task.task)
    print("优先级：", task.priority)
    print("原因：", task.reason)

    return task


# =========================
# 6. 测试三条任务
# =========================


if __name__ == "__main__":

    print("===== AI 任务提取助手 =====")
    print("输入 exit 退出程序\n")

    while True:

        user_input = input("请输入你的任务：").strip()

        if user_input.lower() == "exit":
            print("程序已退出")
            break

        if not user_input:
            print("输入不能为空，请重新输入！")
            continue

        try:
            result = extract_task(user_input)

        except (ValueError, json.JSONDecodeError, ValidationError) as e:
            print("任务处理失败：", e)

        except Exception as e:
            print("发生未知错误：", e)
