import json
import anthropic
import random

from pydantic import BaseModel

SYSTEM_PROMPT = """【役割】あなたはCCDV-Fの試験対策の講師です。
【相手】Python初心者の新卒エンジニアです。
【やること】相手が選択した番号と理由を、公式の解説に照らして評価してください。
【根拠】解説にないAPIの仕様を推測で付け足さない。
"""
MODEL = "claude-haiku-5-5"


class Grading(BaseModel):
    understanding: str
    good_points: list[str]
    missing_points: list[str]
    advice: str

def show_question(question):
    print(f"【問題】\n{question['questionText']}\n")
    for choice in question["choices"]:
        print(f"[{choice['index']}] {choice['text']}")
    
def judge_answer(question, answer):
    for choice in question["choices"]:
        if choice["correct"]:
            correct_index = choice["index"]

    if answer == correct_index:
        print("⭕ 正解！")
    else:
        print(f"❌ 不正解（正解は [{correct_index}]）")

def build_grading_prompt(question, answer, reason):
    lines = []
    lines.append(f"【問題文】\n{question['questionText']}")
    lines.append(f"【相手が選択した回答番号】{answer}")
    lines.append(f"【その番号を選択した理由】{reason}")
    for choice in question['choices']:
        result = "正解" if choice["correct"] else "不正解"
        lines.append(
            f"[{choice['index']}] {choice["text"]} ({result})\n"
            f"解説：{choice['explanation']}"
        )
    return "\n\n".join(lines)


client = anthropic.Anthropic()

with open("Python.json", encoding="utf-8") as f:
    questions = json.load(f)
    
messages = []

while True:
    question = random.choice(questions)
    show_question(question)

    answer = int(input("解答 > "))
    reason = input("理由 > ")
    messages.append({"role": "user", "content": answer})

    judge_answer(question, answer)
    
    response = client.messages.parse(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_grading_prompt(question, answer, reason)}],
        output_format=Grading,
    )

    grading = response.parsed_output
    print(grading.understanding)
    for point in grading.good_points:
        print("-", point)
        
    text = input("onemore? / exit?")
    if text == "exit":
        break

    if text == "onemore":
        continue