import json
import anthropic



SYSTEM_PROMPT = """【役割】あなたはCCDV-Fの試験対策の講師です。
【相手】Python初心者の新卒エンジニアです。
【やること】渡された「公式の解説」に基づいて説明する。
【根拠】解説にないAPIの仕様を推測で付け足さない。
【出力の形】`正解の理由 → 各不正解の理由 → 覚えるポイント1つ`
"""
MODEL = "claude-haiku-5-5"


def build_prompt(question):
    lines = []
    lines.append(f"【問題】\n{question['questionText']}")
    lines.append("【選択肢と公式の解説】")
    for choice in question["choices"]:
        result = "正解" if choice["correct"] else "不正解"
        lines.append(
            f"[{choice['index']}] {choice['text']} ({result})\n"
            f"解説：{choice['explanation']}"
        )

    # 空行でつないで１つの文字列で返す
    return "\n\n".join(lines)

def call_api_and_render(messages):
    with client.messages.stream(
        model=MODEL,
        max_tokens=8000,
        thinking={"type": "adaptive", "display": "summarized"},
        system=SYSTEM_PROMPT,  # 会話全体の決まり事
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        response = stream.get_final_message()

    for block in response.content:
        print(f"--- ブロックの種類: {block.type} ---")

    print("stop_reason:", response.stop_reason)
    print("入力トークン:", response.usage.input_tokens)
    print("出力トークン:", response.usage.output_tokens)

    return response


client = anthropic.Anthropic()

with open("Python.json", encoding="utf-8") as f:
    questions = json.load(f)

messages = []

messages.append({"role": "user", "content": build_prompt(questions[0])})
response = call_api_and_render(messages)
messages.append({"role": "assistant", "content": response.content})

while True:
    text = input("質問 > ").strip()

    if text == "exit":
        break

    if text == "":
        continue

    # 4-3. messages に、user の発言（質問）を追加する
    messages.append({"role": "user", "content": text})
    
    # 4-4. API を呼んで（messages=messages）、返事を表示する
    response = call_api_and_render(messages)

    # 4-5. messages に、assistant の発言（response.content）を追加する
    messages.append({"role": "assistant", "content": response.content})
