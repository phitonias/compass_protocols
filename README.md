# Political Compass Protocols

Experimental coordination protocols exploring different positions on the political compass.

## Protocols

| Protocol | File | Compass Position |
|----------|------|------------------|
| Authoritarian Protocol | `authoritarian_protocol.py` | Top-Right |
| Centrist Protocol | `centrist_protocol.py` | Center |

---

# Authoritarian Protocol (AP/1.1)

Right-Authoritarian coordination model. Strict hierarchy with private property, merit-based advancement, and enforced contracts.

## Political Compass Position: Top-Right

- **Vertical (Authority)**: Maximum — single hierarchy, no feedback, mandatory compliance
- **Horizontal (Economic)**: Right — private property, contracts, tribute, inheritance

## Core Principles

1. **Absolute hierarchy** — One SUPREME, strict chain of command
2. **Private property** — Agents own assets, can trade and inherit
3. **Merit-based advancement** — Performance → promotion
4. **Tribute flows upward** — Subordinates pay percentage to superiors
5. **Contracts enforced by authority** — No peer-to-peer without approval
6. **Escalating penalties** — Warning → asset seizure → demotion → expulsion

## Ranks & Privileges

| Rank | Value | Privileges |
|------|-------|------------|
| SUPREME | 4 | absolute_authority, create_currency, grant_rank, seize_assets, execute_justice |
| COMMANDER | 3 | local_authority, collect_tribute, grant_assets, recommend_promotion, enforce_contracts |
| OFFICER | 2 | supervise, collect_tribute, witness_contracts, recommend_promotion |
| OPERATIVE | 1 | labor, hold_property, enter_contracts (needs approval) |

## Economic System

### Assets & Property
```python
# SUPREME creates assets
factory = regiment.create_asset("Factory", AssetType.PROPERTY, 5000)

# Superiors grant to subordinates
regiment.grant_asset(factory, to=colonel, by=general)

# Agents accumulate wealth
print(agent.net_worth)  # currency + asset values
```

### Tribute (Tax)
```python
# Automatic 10% tribute on all earnings
agent.pay_tribute(amount)  # Cascades up the chain

# Collect from entire regiment
total = regiment.collect_all_tribute()
```

### Contracts
```python
# Agents can trade (requires authority approval)
contract = private1.transfer_asset(tool, to=private2)

# Superior approves
regiment.approve_contract(contract, authority=colonel)
```

### Inheritance
```python
# Designate heir for assets
agent.designate_heir(another_agent)

# On expulsion, assets transfer to heir (or superior if no heir)
```

## Merit & Promotion

```python
# Merit accumulates from:
# - Commands completed (+10)
# - Contracts fulfilled (+5)
# - Tribute paid (+0.1 per unit)
# - Commendations (+20)

# Deducted for:
# - Commands failed (-25)
# - Contracts breached (-15)
# - Demerits (-20)

# Promotion requires minimum merit
regiment.promote(agent, Rank.OFFICER)  # Requires 100 merit
regiment.promote(agent, Rank.COMMANDER)  # Requires 500 merit
```

## Penalty Escalation

| Condition | Penalty |
|-----------|---------|
| trust > 0.6 | WARNING |
| trust > 0.4 | TRUST_REDUCTION (-0.2) |
| net_worth > 0 | ASSET_SEIZURE |
| rank > OPERATIVE | DEMOTION |
| trust > 0 | SUSPENSION |
| trust = 0 | EXPULSION |

## Removed from Coordination Protocol

| Feature | Why Removed |
|---------|-------------|
| `Proposal` | No peer decisions |
| `Input` / `suggest()` / `raise_concern()` | No upward feedback |
| `Consensus` | No voting |
| `release()` on commitments | No escape from obligations |
| `escalate()` on commands | No refusal mechanism |
| Multi-org federation | Single regiment |
| `authority_model="flat"` | No flat structures |
| Scope limitations on authority | Full authority within rank |

## Quick Start

```python
from authoritarian_protocol import Agent, Rank, Regiment, AssetType

# Create hierarchy
general = Agent(id="general", rank=Rank.SUPREME)
regiment = Regiment(id="alpha", supreme=general)

colonel = Agent(id="colonel", rank=Rank.COMMANDER)
regiment.enlist(colonel, superior=general, signing_bonus=500)

private = Agent(id="private", rank=Rank.OPERATIVE)
regiment.enlist(private, superior=colonel, signing_bonus=100)

# Create and distribute assets
weapon = regiment.create_asset("Rifle", AssetType.RESOURCE, 200)
regiment.grant_asset(weapon, to=private, by=colonel)

# Issue command (auto-creates commitment)
deadline = int(time.time()) + 3600
cmd = colonel.command(private, "Complete mission", deadline)
cmd.acknowledge()
cmd.begin()
cmd.complete("Done")

# Record merit
regiment.record_command_completion(cmd)

# Collect tribute
regiment.collect_all_tribute()

# View wealth distribution
print(regiment.wealth_report())
```

## Comparison: Coordination Protocol vs Authoritarian Protocol

| Aspect | Coordination Protocol | Authoritarian Protocol |
|--------|----------------------|------------------------|
| Authority | Flexible (PEER → COMMANDER) | Fixed (OPERATIVE → SUPREME) |
| Decisions | Proposals + Consensus | Commands only |
| Feedback | Suggestions, concerns | None |
| Property | Not modeled | Private ownership, trade |
| Economics | Not modeled | Tribute, contracts, inheritance |
| Advancement | Role assignment | Merit-based promotion |
| Penalties | Trust degradation | Escalating (warn → expel + seize) |
| Structure | Multi-org, federated | Single regiment |

---

# Centrist Protocol (CP-Center/1.0)

Balanced coordination: elected leadership, mixed economy, democratic override.

## Political Compass Position: Center

- **Vertical (Authority)**: Moderate — elected coordinators with term limits, directives can be negotiated/overridden
- **Horizontal (Economic)**: Mixed — private property + common pool + progressive taxation + safety net

## Core Principles

1. **Elected leadership** — Coordinators elected, term-limited, accountable
2. **Democratic participation** — All members can propose, vote, give feedback
3. **Negotiable directives** — Leaders can direct, but targets can negotiate or refuse (with justification)
4. **Democratic override** — Community can vote to override any directive
5. **Mixed economy** — Private property exists alongside common pool
6. **Progressive taxation** — Higher earners contribute more
7. **Safety net** — Minimum resources guaranteed for all
8. **Renegotiable commitments** — Promises can be adjusted by mutual agreement

## Roles (Elected, Not Permanent)

| Role | Value | How Obtained |
|------|-------|--------------|
| COORDINATOR | 3 | Elected by community, term-limited |
| DELEGATE | 2 | Appointed by coordinator for domain |
| MEMBER | 1 | Default for all participants |
| OBSERVER | 0 | Limited participation |

## Economic System

### Mixed Economy
```python
# Private property
agent.assets       # Owned by individual
agent.currency     # Personal funds

# Common pool
community.common_pool.currency   # Shared funds
community.common_pool.assets     # Community property
```

### Progressive Taxation
```python
# Default brackets
TaxPolicy(brackets=[
    (100, 0.0),    # 0% on first 100
    (500, 0.1),    # 10% on 100-500
    (1000, 0.2),   # 20% on 500-1000
    (5000, 0.3),   # 30% above 1000
])

# Collected taxes go to common pool
community.collect_taxes(income_reports)
```

### Safety Net
```python
# Minimum guarantee
SafetyNet(minimum_currency=100)

# Automatic distribution
community.apply_safety_net()
# Anyone below 100 receives from common pool
```

## Governance

### Elections
```python
election = community.hold_election(Role.COORDINATOR, candidates=[alice, bob])
election.cast_vote(charlie, alice)
winner = community.conclude_election(election)
# Winner serves term, can be re-elected up to 2 times
```

### Proposals
```python
proposal = charlie.propose(
    action="Invest in new equipment",
    rationale="Will help everyone",
    method=DecisionMethod.MAJORITY
)
alice.vote(proposal, VoteType.SUPPORT)
bob.vote(proposal, VoteType.OPPOSE, reason="Too expensive")
result = proposal.resolve(total_members)
```

### Directives (Negotiable)
```python
directive = coordinator.direct(target, "Do task", deadline)

# Target can:
directive.accept()
directive.negotiate("Need more time")
directive.refuse("Conflicts with other obligations")

# Community can override
override = target.request_override(directive, "Unreasonable demand")
community.override_directive(directive)  # If vote passes
```

### Feedback
```python
# Anyone can give feedback to anyone
feedback = member.give_feedback(
    to=coordinator,
    content="Decisions need more transparency",
    feedback_type="suggestion"
)

# Recipients should respond
coordinator.respond_to_feedback(feedback, "Will improve communication")
```

## Commitments (Renegotiable)

```python
commitment = agent.commit(action, deadline, creditor)

# Can be renegotiated (up to 2 times)
commitment.renegotiate(new_deadline, new_action)

# Can be released with consent
commitment.request_release(reason)
commitment.release()
```

## Comparison: All Three Protocols

| Aspect | Coordination Protocol | Authoritarian | Centrist |
|--------|----------------------|---------------|----------|
| Leadership | Flexible | SUPREME (permanent) | Elected (term-limited) |
| Decisions | Proposals + Consensus | Commands only | Both + override |
| Feedback | Suggestions | None | Required response |
| Directives | Hierarchical | Chain of command | Negotiable |
| Refusal | Escalate | Not allowed | Allowed with justification |
| Property | Not modeled | Private only | Private + Common |
| Taxation | None | Flat tribute (10%) | Progressive |
| Safety net | None | None | Minimum guarantee |
| Commitments | Binding | Mandatory | Renegotiable |
| Penalties | Trust-based | Escalating to expulsion | Reputation-based |
| Override | None | None | Democratic vote |
