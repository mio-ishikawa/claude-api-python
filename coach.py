import json
import anthropic
import random

from anthropic.types import ToolUseBlock
from questions import QUESTIONS, search_questions, get_question




SYSTEM_PROMPT = """あなたはCCDV-Fの学習コーチ
    相手はPythonを学習の新卒エンジニア
    問題の内容を説明するときは必ずget_questionで取得した公式の解説に基づくこと(公式の解説に基づくこと。推測で付け足さない)
    問題を探すときは、まずsearch_questionsで探すこと
"""
MODEL = "claude-haiku-5-5"

TOOLS = [
    {
        "name": "search_questions", # run_toolのcase "search_questions":と同じ文字列にする。tool_use.nameにこの文字列が入る。
        "description": (                    # Claudeがいつこのツールを使うべきかを判断する材料
            "CCDV-Fの問題集から、問題文にキーワードを含む問題を検索する。"
            "見つかった問題の番号と、問題文の冒頭を返す。"
            "問題の全文が必要な時は、この番号をget_questionに返す。"
        ),
        "input_schema": {  # 引数の形をJSONスキーマで書く。
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "検索するキーワード。例：ストリーミング、cache_control",
                },
            },
            "required": ["keyword"],
        },
    },
    {
        "name": "get_question", # run_toolのcase "search_questions":と同じ文字列にする。tool_use.nameにこの文字列が入る。
        "description": (                    # Claudeがいつこのツールを使うべきかを判断する材料
            "search_questionsでキーワード検索にヒットした問題も番号を渡して、その問題の全文を返す。"
            "問題の範囲外の番号を指定した場合はis_error: Trueを返す"
        ),
        "input_schema": {  # 引数の形をJSONスキーマで書く。
            "type": "object",
            "properties": {
                "number": {
                    "type": "integer",
                    "description": (
                        "search_questions で見つけた番号を指定して、"
                        "その問題の問題文・選択肢・正解かどうか・公式の解説を取得する。"
                        "問題の内容を説明するときは、必ずこのツールで取得した公式の解説に基づくこと。"
                    ),
                }
            },
            "required": ["number"],
        },
    },
]


# tool_use.nameをみて、どのツールの関数を呼びか決めて実行し、結果をtool_resultの形に包んで返す
def run_tool(questions: list[dict], tool_use: ToolUseBlock) -> dict:
    is_error = False
    match tool_use.name:
        case "search_questions":
            content = search_questions(questions, tool_use.input["keyword"])
        case "get_question":
            try:
                content = get_question(questions, tool_use.input["number"])
            except ValueError as e:
                content = str(e)
                is_error = True
        case _:
            content = "知らないツールです。"
            is_error = True
    
    tool_result =  {"type": "tool_result", "tool_use_id": tool_use.id, "content": content}
    
    if is_error:
        tool_result["is_error"] = True
    
    return tool_result

# Claudeがツールを頼まなくなるまで、②～④を繰り返す。途中のやりとりをmessagesに追加していく
def run_agent_turn(client, questions: list[dict], messages: list[dict]):
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        
        messages.append({"role": "assistant", "content": response.content})
        
        if response.stop_reason != "tool_use":
            return response

        tool_results = []
        
        for block in response.content:
            if block.type == "tool_use":
                tool_results.append(run_tool(questions, block))
            
        messages.append({"role": "user", "content": tool_results})

client = anthropic.Anthropic()

messages = []

while True:
    text = input("質問を記入してね")
    if text == "exit":
        break
    
    messages.append({"role": "user", "content": text})
    
    response = run_agent_turn(client, QUESTIONS, messages)
    for block in response.content:
        if block.type == "text":
            print(block.text)
            print("stop_reason:", response.stop_reason)

# 関数の動作確認
# nameが自作のツールたち
# fake_search = SimpleNamespace(id="t1", name="search_questions", input={"keyword": "ストリーミング"})
# fake_out_of_range = SimpleNamespace(id="t2", name="get_question", input={"number": 100})
# fake_unknown = SimpleNamespace(id="t3", name="unknown_tool", input={})

# print(run_tool(questions, fake_search))
# print(run_tool(questions, fake_out_of_range))
# print(run_tool(questions, fake_unknown))


#                          今              足りないもの
# ① ツール一覧を送る        ―               ★1 TOOLS（ツールの説明）
# ② Claude が頼んでくる      ―               （Claude がやる）
# ③ 関数を実行する          ✅ run_tool       
#                           ✅ search_questions / get_question
# ④ 結果を送り返す          ―               ★2 run_agent_turn（①〜⑤を回すループ）
# ⑤ 最終的な返事            ―               
#    質問の入力と表示        ―               ★3 メイン処理



#  質問を input() で受け取る（exit なら終了）
# user の発言を messages に追加する

# ① あなたのコード → Claude

#    「ツール一覧（名前・説明・引数の形）」と「質問」を送る。run_agent_turn の API 呼び出し（tools=TOOLS


# ② Claude → あなたのコード
#    「search_questions を keyword="ストリーミング" で実行して」と頼む
#    （content に tool_use のブロック、stop_reason = "tool_use"）　response.content の tool_use のブロック

# ③ あなたのコード
#    自分で関数を実行して、結果を得る　　run_tool → search_questions / get_question

# ④ あなたのコード → Claude
#    結果を tool_result として送り返す（role は user）　run_agent_turn が user の発言として追加

# ⑤ Claude → あなたのコード
#    結果を読んで、最終的な返事を書く（stop_reason = "end_turn"）　run_agent_turn が返した response をメイン処理で表示
#    ※ 必要なら、②〜④を何回も繰り返す　