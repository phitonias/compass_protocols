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
