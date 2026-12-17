import json
import anthropic

SYSTEM_PROMPT = "あなたはCCDV-Fの学習コーチです。この後に渡す問題の JSON に基づいて説明すること"

MODEL = "claude-haiku-5-5"

with open("Python.json", encoding="utf-8") as f:
    questions = json.load(f)
    
slim_questions = [
    {"questionLabel": q["questionLabel"], "questionText": q["questionText"], "choices": q["choices"], "correctIndexes": q["correctIndexes"]}
    for q in questions
]

slim_questions_json = json.dumps(slim_questions, ensure_ascii=False)

client = anthropic.Anthropic()
messages = []
def call_coach():
    while True:
        text = input("質問 > ")
        if text == "exit":
            break
        
        if text == "":
            continue
        
        messages.append({"role": "user", "content": text})
        
        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=4000,
                cache_control={"type": "ephemeral"}, #ephemeral　←　一時的な
                system=[
                    {"type": "text", "text": SYSTEM_PROMPT},
                    {"type": "text", "text": slim_questions_json, "cache_control": {"type": "ephemeral"}},
                ],
                messages=messages
            )
        except (anthropic.RateLimitError, anthropic.APIConnectionError) as e:
            messages.pop()
            print("時間をおいて、もう一度試してください")
            continue
        except (anthropic.BadRequestError, anthropic.APIStatusError) as e:
            messages.pop()
            print(f"ステータス: {e.status_code}")
            print(f"エラー: {e.message}")
            continue
        
        messages.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if block.type == "text":
                print(block.text)
        print("stop_reason:", response.stop_reason)
        print("キャッシュ", response.usage.cache_creation_input_tokens)
        print("読み込み", response.usage.cache_read_input_tokens)
        print("入力", response.usage.input_tokens)
    
call_coach()