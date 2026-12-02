from client import client, MODEL

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {
            "role": "system",
            "content": "你是一个专业的Python编程助手。"
        },
        {
            "role": "user",
            "content": "请解释什么是Python异步编程。"
        }
    ],
    extra_body={
        "thinking": {"type": "disabled"}
    }
)

answer = response.choices[0].message.content

print(answer)