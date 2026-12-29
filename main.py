"""Tiny prompt caching demo with the Claude API.

The long handbook is sent with every question. `cache_control` asks the API to
keep it on the server, so later requests read it back at a fraction of the price.
"""

import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

HERE = Path(__file__).parent
MODEL = "claude-opus-5-6"
CACHE_READ_RATE = 0.05   # price of a cached token, compared with a normal one (Opus 5.6)
CACHE_WRITE_RATE = 1.25  # price of writing a token to the cache (5-minute cache)

QUESTIONS = [
    "Can I return an opened keyboard after three weeks?",
    "How much is express shipping?",
    "What does the warranty not cover?",
]


def ask(client: anthropic.Anthropic, handbook: str, question: str):
    return client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        output_config={"effort": "low"},
        # If the model declines a request, the API retries it on another model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=[
            {"type": "text", "text": "Answer in one or two sentences, using only this handbook."},
            # Everything up to and including this block is cached.
            # It must be identical on every request: no dates, names or IDs in it.
            {"type": "text", "text": handbook, "cache_control": {"type": "ephemeral"}},
        ],
        # The part that changes goes after the cached part.
        messages=[{"role": "user", "content": question}],
    )


def main():
    load_dotenv(HERE / ".env")
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("Put your ANTHROPIC_API_KEY in .env (see .env.example).")

    client = anthropic.Anthropic()
    handbook = (HERE / "handbook.txt").read_text(encoding="utf-8")
    total_full = total_cached = 0

    for question in QUESTIONS:
        response = ask(client, handbook, question)

        answer = " ".join(b.text for b in response.content if b.type == "text")
        print(f"\nQ: {question}\nA: {answer or f'(no answer: {response.stop_reason})'}")

        usage = response.usage
        new = usage.input_tokens
        written = usage.cache_creation_input_tokens or 0
        read = usage.cache_read_input_tokens or 0
        print(f"   input tokens: {new} new, {written} written to cache, {read} read from cache")

        total_full += new + written + read
        total_cached += new + written * CACHE_WRITE_RATE + read * CACHE_READ_RATE

    print(f"\nInput cost without caching: {total_full:.0f} tokens at full price")
    print(f"Input cost with caching:    {total_cached:.0f} tokens at full price")
    print(f"Saved on input: {1 - total_cached / total_full:.0%}")


if __name__ == "__main__":
    main()
