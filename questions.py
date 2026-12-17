import json

with open("Python.json", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

# 問題文・選択肢・正解か・公式の解説を、読みやすい文字列にする
def format_question(question: list[dict]) -> str:
    lines = []
    lines.append(f"【問題】\n{question['questionText']}")
    lines.append("【選択肢と公式の解説】")
    for choice in question["choices"]:
        result = "正解" if choice["correct"] else "不正解"
        lines.append(
            f"[{choice['index']}] {choice['text']} ({result})\n"
            f"解説：{choice['explanation']}"
        )


    return "\n\n".join(lines)


# 問題文にkeywordを含む問題の「番号＋冒頭80文字」を1行ずつ並べた文字列。見つからなければ「該当する問題はありません」
def search_questions(questions: list[dict], keyword: str) -> str:
    match_questions = []
    for i, question in enumerate(questions):
        if keyword in question['questionText']:
            match_questions.append(f"番号 {i}: {question['questionText'][:80]}")
    
    if not match_questions:
        return "該当する問題はありません"
    
    return "\n".join(match_questions)

# format_questionの結果。番号が範囲外なら例外を投げる
def get_question(questions: list[dict], number: int) -> str:
    if number < 0 or len(questions) <= number:
        raise ValueError(f"番号 {number} の問題はありません。0〜{len(questions) - 1} の番号を指定してください。")
    
    return format_question(questions[number])
