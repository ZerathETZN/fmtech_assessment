# Task 5 – Agentic AI: Safety & Reliability Architecture

The pilot agent failed in three different ways, and they're worth treating
as separate problems rather than one vague "the AI messed up": it
hallucinated sales figures, it ignored warehouse constraints, and it tried
to order 10,000 units of a discontinued product. Each one is missing a
different layer, and moving this agent to production means building all
three rather than just adding more instructions and hoping it behaves.

**Context engineering** is what prevents the delusion at its source. 
Before drafting, agents should not rely on their own "memory" of sales trends. 
Instead, they should be given accurate, timestamped data from the systems of record, 
including recent sales velocity, stock status, and warehouse constraints. 
When asked "how much should we order?" without genuine data, 
an LLM may confidently generate a believable answer. 
When an LLM receives last month's genuine sell-through figures, 
it no longer needs to rely on a non-existing figure.

**Prompt engineering** enables the model to demonstrate its effectiveness 
rather than simply providing a numerical output. To prevent the model from 
experiencing hallucinations, it should be instructed not to use any figures 
that are not part of the given data. To ensure accuracy, the output should be 
structured and provide a short justification for each item, linking the desired 
amount to actual sales velocity. A model that cannot explain a figure against 
real data is prone to errors during review. While prompting increases the 
likelihood of positive behaviour, it does not ensure it.

**Harness engineering** is the layer that doesn't trust the model at all.
Even a well-grounded, well-prompted model can still emit a bad value
occasionally, so there needs to be a deterministic check sitting between
the model and the warehouse. This harness should re-check every item
against the same trusted data used to build the prompt, not against
whatever the model claims about itself: does the product actually exist,
is it still active (not discontinued), does the quantity fit within the
warehouse's physical limit, and the check that generalizes past the
original incident, is the quantity wildly out of proportion to how fast
the product actually sells. That last check is what would have caught the
10,000 unit order even if the product hadn't been discontinued, since the
number is too absurd relative to real demand regardless of status.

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
