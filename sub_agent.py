# sub_agent.py
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AgentDefinition, HookMatcher, ResultError
from agent import MODEL, server, print_message, check_question_number, check_tool_permission


async def main():
    options = ClaudeAgentOptions(
        model=MODEL,
        setting_sources=[],
        max_turns=10,
        mcp_servers={"ccdvf": server},
        can_use_tool=check_tool_permission,
        allowed_tools=["mcp__ccdvf__search_questions", "mcp__ccdvf__get_question", "Agent"],
        tools=["Agent"],
        hooks={
            "PreToolUse": [
                HookMatcher(matcher="mcp__ccdvf__get_question", hooks=[check_question_number]),
            ],
        },
        agents={
            "quiz-maker": AgentDefinition(
                description="CCDV-Fの練習問題を新しく作るときに使う",
                prompt="あなたは練習問題を作る係です。get_questionで元の問題を読み、同じテーマで新しい4択の問題を1つ作ってください。",
                tools=["mcp__ccdvf__search_questions", "mcp__ccdvf__get_question"],
                model=MODEL,
            ),
        },
    )
    try:
        async for message in query(prompt="番号10の問題を出して", options=options):
            print_message(message)
    except ResultError as e:
        print(f"エージェントが失敗で終わりました。: {e.subtype}")

if __name__ == "__main__":
    asyncio.run(main())