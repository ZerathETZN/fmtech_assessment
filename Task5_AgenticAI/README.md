# Task 5 – Agentic AI: Safety & Reliability Architecture

The pilot agent failed in three different ways, and they're worth treating
as separate problems rather than one vague "the AI messed up": it
hallucinated sales figures, it ignored warehouse constraints, and it tried
to order 10,000 units of a discontinued product. Each one is missing a
different layer, and moving this agent to production means building all
three rather than just adding more instructions and hoping it behaves.

**Context engineering** is what stops the hallucination at the source. The
agent should never be allowed to answer from its own general "memory" of
sales trends — before it drafts anything, it should be handed real,
timestamped numbers pulled from the actual systems of record: recent sales
velocity, current stock status, warehouse limits. An LLM asked "how much
should we order?" with no real data in front of it will confidently invent
something plausible-sounding. An LLM that's actually been given last
month's real sell-through numbers has nothing left to hallucinate — the
number it needs is just there.

**Prompt engineering** is what makes the model show its work instead of
just outputting a number. The instructions given to the model should
explicitly forbid using any figure that isn't in the data it was just
handed, closing the hallucination path a second time at the instruction
level. And the output should be forced into a structured format that
requires a short justification per item, tying the requested quantity back
to real sales velocity — a model that can't justify a number against real
data is a model whose mistakes are easy to catch in review. Prompting alone
is still probabilistic, though — it raises the odds of good behavior, it
doesn't guarantee it.

**Harness engineering** is the layer that doesn't trust the model at all.
Even a well-grounded, well-prompted model can still emit a bad value
occasionally, so there needs to be a deterministic check sitting between
the model and the warehouse. This harness should re-check every item
against the same trusted data used to build the prompt, not against
whatever the model claims about itself: does the product actually exist,
is it still active (not discontinued), does the quantity fit within the
warehouse's physical limit, and — the check that generalizes past the
original incident — is the quantity wildly out of proportion to how fast
the product actually sells. That last check is what would have caught the
10,000-unit order even if the product hadn't been discontinued, since the
number is absurd relative to real demand regardless of status.

Two design choices are worth being explicit about. Capping an order to the
warehouse's physical limit is safe to do automatically, since space is a
fact, not a judgment call. But a quantity that just looks statistically odd
is a judgment call, and silently shrinking it to some heuristic number
would hide that the model got something wrong — that should go to a human
for review instead of being auto-corrected. And a hard capacity limit and a
demand-based sanity check are two independent numbers that will sometimes
disagree with each other — an order capped to fit the warehouse can still
look anomalous against typical sell-through. That's not something to
paper over; it's a genuine tuning tradeoff between not overstocking and not
blindly trusting a number just because it fits, and it would need tuning
per product category with real data rather than one fixed global rule.