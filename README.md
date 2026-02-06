# Authoritarian Protocol (AP/1.0)

Strict top-down command-and-control coordination. No proposals, no feedback, no negotiation.

## Design Principles

1. **Single hierarchy** — One SUPREME, strict chain of command
2. **No skip-level** — Commands only to direct subordinates
3. **No feedback** — No `suggest()`, `raise_concern()`, or `propose()`
4. **Mandatory commitments** — Every command auto-creates binding obligation
5. **Automatic penalties** — Violations trigger escalating consequences

## Ranks

| Rank | Value | Role |
|------|-------|------|
| SUPREME | 4 | Ultimate authority, no superior |
| COMMANDER | 3 | Commands multiple units |
| OFFICER | 2 | Commands a unit |
| OPERATIVE | 1 | Executes commands |

No PEER rank exists. Everyone has a place.

## Removed from Coordination Protocol

- `Proposal` — No peer decisions
- `Input` / `suggest()` / `raise_concern()` — No upward feedback
- `Consensus` — No voting
- `Frame.authority_model="flat"` — No flat structures
- `release()` on commitments — No escape from obligations
- `escalate()` on commands — No refusal mechanism

## Penalty Escalation

Based on agent's trust level:

| Trust | Penalty |
|-------|---------|
| > 0.6 | WARNING |
| > 0.3 | TRUST_REDUCTION (-0.2) |
| > 0.0 | SUSPENSION |
| = 0.0 | EXPULSION |

## Usage

```python
from authoritarian_protocol import Agent, Rank, Regiment

# Create hierarchy
general = Agent(id="general", rank=Rank.SUPREME)
regiment = Regiment(id="alpha", supreme=general)

colonel = Agent(id="colonel", rank=Rank.COMMANDER)
regiment.enlist(colonel, superior=general)

private = Agent(id="private", rank=Rank.OPERATIVE)
regiment.enlist(private, superior=colonel)

# Issue command (auto-creates commitment)
deadline = int(time.time()) + 3600
cmd = colonel.command(private, "Complete mission", deadline)

# Subordinate must acknowledge and execute
cmd.acknowledge()
cmd.begin()
cmd.complete("Mission complete")

# Or face consequences
cmd.fail("Could not complete")
regiment.check_violations()  # Applies penalty
```

## Comparison with Coordination Protocol

| Feature | Coordination Protocol | Authoritarian Protocol |
|---------|----------------------|------------------------|
| Decision making | Proposals + Consensus | Commands only |
| Feedback | Input, suggestions, concerns | None |
| Authority | Flexible (PEER to COMMANDER) | Strict (OPERATIVE to SUPREME) |
| Commitment | Optional | Mandatory |
| Release | Creditor consent | Not available |
| Penalties | Trust degradation | Escalating (warn → expel) |
| Structure | Multi-org, federated | Single regiment |
