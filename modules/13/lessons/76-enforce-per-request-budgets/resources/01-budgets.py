AI Agents with Python: RAG, Tools and Evaluation — Lesson 76: Enforce Per-Request Budgets
Resource: budgets.py
Purpose: Run a credential-free, synthetic demonstration of early call, token, user-quota, and deadline enforcement.

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class Prepared:
    prompt: str
    input_bound: int  # Supplied by trusted preparation code, not the requester.


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int
    complete: bool


@dataclass
class Quota:
    limit: int
    used: int = 0

    def reserve(self, amount: int) -> bool:
        if self.used + amount > self.limit:
            return False
        self.used += amount
        return True

    def settle(self, reserved: int, actual: int) -> None:
        if not 0 <= actual <= reserved:
            raise ValueError('Usage exceeds reservation')
        self.used -= reserved - actual


class DemoAdapter:
    async def generate(
        self, prepared: Prepared, max_output_tokens: int, delay: float
    ) -> Usage:
        await asyncio.sleep(delay)
        # Synthetic usage for the prepared example; no provider is contacted.
        return Usage(8, 4, True)


async def request(
    quota: Quota, adapter: DemoAdapter, prepared: Prepared, delays: tuple[float, ...]
) -> str:
    call_limit = 1
    token_limit = 24
    output_limit = 4
    calls = 0
    tokens_used = 0
    loop = asyncio.get_running_loop()
    deadline = loop.time() + 1.0

    for delay in delays:
        if loop.time() >= deadline:
            return 'stopped: deadline'
        if calls >= call_limit:
            return 'stopped: call limit'
        allowance = prepared.input_bound + output_limit
        if allowance > token_limit - tokens_used:
            return 'stopped: token limit'
        if not quota.reserve(allowance):
            return 'stopped: user quota'

        calls += 1  # Count the attempt before contacting the adapter.
        tokens_used += allowance
        remaining = deadline - loop.time()
        if remaining <= 0:
            return 'stopped: deadline'  # Keep reservation: usage is unknown.
        try:
            result = await asyncio.wait_for(
                adapter.generate(prepared, output_limit, delay), timeout=remaining
            )
        except TimeoutError:
            return 'stopped: deadline'  # Remote work might have continued.

        if (
            result.input_tokens < 0
            or result.output_tokens < 0
            or result.input_tokens > prepared.input_bound
            or result.output_tokens > output_limit
        ):
            return 'stopped: usage exceeds reservation'
        actual = result.input_tokens + result.output_tokens
        quota.settle(allowance, actual)
        tokens_used -= allowance - actual
        if not result.complete:
            return 'stopped: incomplete'

    return 'completed'


async def main() -> None:
    adapter = DemoAdapter()
    prepared = Prepared('Where is the reset guide?', 8)
    one_user = Quota(12)
    print('first:', await request(one_user, adapter, prepared, (0.0,)))
    print('same user:', await request(one_user, adapter, prepared, (0.0,)))
    print('two calls:', await request(Quota(24), adapter, prepared, (0.0, 0.0)))
    print(
        'too large:',
        await request(Quota(24), adapter, Prepared(prepared.prompt, 21), (0.0,)),
    )
    print('slow:', await request(Quota(12), adapter, prepared, (2.0,)))


if __name__ == '__main__':
    asyncio.run(main())

# Run: python budgets.py
# On Windows, if applicable: py budgets.py

Verified course plan date: 2026-10-23