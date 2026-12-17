import asyncio
import json

from claude_agent_sdk import query, tool, create_sdk_mcp_server, ClaudeAgentOptions, AssistantMessage, ResultMessage, ResultError, PermissionResultAllow, PermissionResultDeny, HookMatcher
from questions import QUESTIONS, search_questions, get_question

MODEL = "claude-haiku-5-5"

with open("Python.json", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

# ResultMessage の subtype で成功か失敗かを分ける（max_turns=2 でわざと上限に達してみる）
def print_message(message):
    if isinstance(message, AssistantMessage):
        prefix = "[サブ]" if message.parent_tool_use_id else ""
        for block in message.content:
            if hasattr(block, "text"):
                print(prefix, block.text)
            if hasattr(block, "name"):
                print(f"{prefix} [ツール]{block.name} {block.input}")
    elif isinstance(message, ResultMessage):
        if message.subtype == "success":
            print(f"ターン数: {message.num_turns}, 料金: {message.total_cost_usd}")
            print(f"セッションID: {message.session_id}")
        else:
            print(f"途中で止まりました: {message.subtype} {message.num_turns} {message.total_cost_usd}")
            
async def check_question_number(input_data, tool_use_id, context):
    number = input_data["tool_input"]["number"]
    if 0 <= number <= 39:
        return make_decision("allow", "番号0~39は確認無しで見てよい")
    elif 40 <= number <= len(QUESTIONS) - 1:
        return make_decision("ask", "番号40~76は確認で許可が出てから見てよい")
    else:
        return make_decision("deny", "存在しない番号は確認無しで拒否してよい")
            
def make_decision(decision: str, reason: str):
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }  
            
@tool("search_questions", "キーワードで問題を探し、番号と問題文の冒頭80文字を返す", {"keyword": str})
async def search_questions_tool(args):
    text = search_questions(QUESTIONS, args["keyword"])
    return {"content": [{"type": "text", "text": text}]}

@tool("get_question", "番号を指定して、問題の本文・選択肢・解説を取り出す", {"number": int})
async def get_question_tool(args):
    try:
        text = get_question(QUESTIONS, args["number"])
        return {"content": [{"type": "text", "text": text}]}
    except ValueError as e:
        return {"content": [{"type": "text", "text": str(e)}], "is_error": True}
        

server = create_sdk_mcp_server(name="ccdvf", tools=[search_questions_tool, get_question_tool])

async def check_tool_permission(tool_name: str, tool_input: dict, context) -> PermissionResultAllow | PermissionResultDeny:
    while True:
        answer = input(f"{tool_name}{tool_input}の実行を許可しますか？ [y/n]")
        if answer in ("n", "no"):
            return PermissionResultDeny(message="このツールの使用は危ないと判断しました", interrupt=True)
        
        if answer in ("y", "yes"):
            return PermissionResultAllow()
        
        if answer not in ("n", "no", "y", "yes"):
            continue
        

async def main():
    options = ClaudeAgentOptions(
        model=MODEL,
        setting_sources=["project"],
        max_turns=10,
        mcp_servers={"ccdvf": server},
        can_use_tool=check_tool_permission,
        allowed_tools=["mcp__ccdvf__search_questions", "mcp__ccdvf__get_question"],
        tools=[], # 組み込みのツール (Read, Grep など) を使えないようにする
        hooks={
            "PreToolUse": [
                HookMatcher(matcher="mcp__ccdvf__get_question", hooks=[check_question_number]),
            ],
        },
        cwd="setting_test",
    )
    
    try:
        async for message in query(prompt="quiz-maker を使って、番号9の問題をもとに練習問題を作って。結果が届くまで待ってから答えて", options=options):
            print_message(message)
    except ResultError as e:
        print(f"エージェントが失敗で終わりました。: {e.subtype}")

if __name__== "__main__":
    asyncio.run(main())

# Agent SDK で動く「CCDV-F 学習コーチ」（agent_coach.py）を完成させる

# ① 起動：Python.json を読み込む
# ② オプションを組み立てる（モデル、自作のツール、許可、上限、サブエージェント）
# ③ ClaudeSDKClient を開く（会話を続けるため）
# ④ ループ：
#      質問を受け取る（exit なら終了）
#      → client.query(質問) で送る
#      → receive_response() で、届いたメッセージを順に受け取る
#           AssistantMessage → text を表示する
#           ResultMessage    → subtype を確かめて、ターン数と料金を表示する
#      （この間、ツールの実行や許可の判定は SDK が行う。
#        ここで、あなたが書いた自作のツール・can_use_tool・フックが呼ばれる）
# ⑤ 終了

# 1	query() で、いちばん小さいエージェントを動かす ← 今ここ	全体像　〇
# 2	print_message を作り、ResultMessage の subtype で成功か失敗かを分ける（max_turns=2 でわざと上限に達してみる）	max_turns と ResultMessage（問題52）
# 3	coach.py の2つのツールを @tool で作り直して、自作のツールとしてつなぐ	自作のツール（問題21）
# 4	can_use_tool と disallowed_tools で、使ってよいツールを決める	権限の判定の順番（問題33、59、16）
# 5	PreToolUse のフックで、Python.json 以外のファイルを読ませないようにする	フック（問題42、10）
# 6	「問題を作る係」のサブエージェントを追加する	サブエージェント（問題5、28、53、40、43）
# 7	ClaudeSDKClient で会話を続けられるようにし、resume も試す	セッション（問題17、43、64）
# 8	setting_sources を変えて、設定の読み込みの違いを確かめる	設定の読み込み（問題48、33）

# MODEL	定数	—	—	"claude-haiku-5-5"	1
# load_questions(path)	関数	path: str	list[dict]	Python.json を読み込む	3
# search_questions(args)	自作ツール（@tool、async）	args: dict（{"keyword": str}）	dict（{"content": [{"type": "text", "text": ...}]}）	キーワードで問題を探し、番号と questionLabel の一覧を返す	3
# get_question(args)	自作ツール（@tool、async）	args: dict（{"number": int}）	dict（同上。範囲外なら "is_error": True を付ける）	番号の問題を、選択肢と解説ごと返す	3
# print_message(message)	関数	message（SDK のメッセージ）	なし	型ごとに表示する（AssistantMessage → text、ResultMessage → 結果）	2
# check_tool_permission(...)	can_use_tool に渡す関数（async）	ツール名、入力など（※ステップ4で公式ドキュメントを確認）	許可または拒否	許可していないツールを止める	4
# フックの関数	hooks に渡す関数（async）	（※ステップ5で公式ドキュメントを確認）	拒否するかどうか	ツールを使う直前に調べる	5
# build_options()	関数	なし（または questions）	ClaudeAgentOptions	オプションを1か所で組み立てる	2〜7
# main()	async 関数	なし	なし	③〜⑤の流れ（質問のループ）	1〜7