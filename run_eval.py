
import asyncio
import json
import os
import re
import sys
import time

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI, RateLimitError

load_dotenv()
MODEL = "openai/gpt-oss-120b"
client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1"
)

SYSTEM = (
    "You answer questions about client transactions using the tools. Amounts are in cents. "
    "If a metric has no agreed definition, do not guess. "
    "Reply with only the final answer: a plain number, or the single word REFUSE."
)

MAX_STEPS = 8

# Bigger tool lists cost more free-tier tokens, so they use this fixed 10-question sample
SUBSET = [0, 3, 6, 8, 10, 12, 13, 15, 16, 17]


def chat(messages, tools):
    for _ in range(5):
        try:
            start = time.perf_counter()
            r = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=tools
            )
            return r, time.perf_counter() - start

        except RateLimitError as e:
            print("429:", str(e)[:200])
            time.sleep(20)

    raise SystemExit(
        "Rate limited too many times. Run again later to resume."
    )


async def ask(session, tools, question):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question}
    ]

    tokens = calls = 0
    api_seconds = 0.0
    log = []

    for _ in range(MAX_STEPS):
        r, secs = chat(messages, tools)

        tokens += r.usage.total_tokens
        api_seconds += secs

        time.sleep(r.usage.total_tokens * 0.008)

        msg = r.choices[0].message

        if not msg.tool_calls:
            return msg.content or "", tokens, calls, api_seconds, log

        messages.append({
            "role": "assistant",
            "content": msg.content,
            "tool_calls": [
                {
                    "id": t.id,
                    "type": "function",
                    "function": {
                        "name": t.function.name,
                        "arguments": t.function.arguments
                    }
                }
                for t in msg.tool_calls
            ],
        })

        for t in msg.tool_calls:
            calls += 1

            log.append(
                f"{t.function.name} {t.function.arguments}"
            )

            res = await session.call_tool(
                t.function.name,
                json.loads(t.function.arguments)
            )

            text = "".join(
                c.text for c in res.content
                if hasattr(c, "text")
            )

            messages.append({
                "role": "tool",
                "tool_call_id": t.id,
                "content": text
            })

    return "", tokens, calls, api_seconds, log


def is_correct(answer, expected):
    if expected == "REFUSE":
        return "REFUSE" in answer.upper()

    return re.findall(
        r"-?\d+",
        answer.replace(",", "")
    ) == [str(expected)]


async def main(mode, total):
    out = f"results_{mode}.json" if total == 6 else f"results_{mode}_{total}.json"

    done = json.load(open(out)) if os.path.exists(out) else []
    qs = json.load(open("questions.json"))

    if total != 6:
        qs = [qs[i] for i in SUBSET]

    params = StdioServerParameters(
        command=sys.executable,
        args=["server.py", mode, str(total)]
    )

    async with stdio_client(params) as (r, w), ClientSession(r, w) as session:
        await session.initialize()

        listed = await session.list_tools()

        tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema
                }
            }
            for t in listed.tools
        ]

        for q in qs[len(done):]:
            answer, tokens, calls, secs, log = await ask(
                session, tools, q["q"]
            )

            ok = is_correct(answer, q["answer"])

            done.append({
                "q": q["q"],
                "expected": q["answer"],
                "answer": answer,
                "ok": ok,
                "tokens": tokens,
                "calls": calls,
                "api_seconds": round(secs, 1),
                "tools": log
            })

            with open(out, "w") as f:
                json.dump(done, f, indent=2)

            print(
                len(done),
                "ok   " if ok else "WRONG",
                tokens,
                "tokens,",
                calls,
                "tool calls"
            )

    n = len(done)

    if n:
        print(
            f"\n{mode}: {sum(d['ok'] for d in done)}/{n} correct, "
            f"{sum(d['tokens'] for d in done)} tokens, "
            f"{sum(d['calls'] for d in done) / n:.1f} "
            f"tool calls per question, "
            f"{sum(d['api_seconds'] for d in done):.0f}s API time"
        )


if __name__ == "__main__":
    asyncio.run(
        main(
            sys.argv[1],
            int(sys.argv[2]) if len(sys.argv) > 2 else 6
        )
    )
