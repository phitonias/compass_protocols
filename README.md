# Political Compass Protocols

Experimental coordination protocols exploring different positions on the political compass.

```
                    AUTHORITARIAN
                         ▲
            AUTH-LEFT    │    AUTH-RIGHT
            (stub)       │    ✓ implemented
                         │
    LEFT ◄───────────────┼───────────────► RIGHT
                         │
            LIB-LEFT     │    LIB-RIGHT
            ✓ implemented│    ✓ implemented
                         ▼
                    LIBERTARIAN

                      CENTER
                    ✓ implemented
```

## Protocols

| Position | Version | File | Status |
|----------|---------|------|--------|
| Top-Right | AUTH-RIGHT/1.1 | `authoritarian_protocol.py` | ✓ Implemented |
| Top-Left | AUTH-LEFT/1.0 | `authoritarian_left_protocol.py` | Stub |
| Center | CENTER/1.0 | `centrist_protocol.py` | ✓ Implemented |
| Bottom-Left | LIB-LEFT/1.0 | `libertarian_left_protocol.py` | ✓ Implemented |
| Bottom-Right | LIB-RIGHT/1.0 | `libertarian_right_protocol.py` | ✓ Implemented |

---

# Authoritarian Protocol (AUTH-RIGHT/1.1)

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

# Authoritarian-Left Protocol (AUTH-LEFT/1.0) — STUB

Central planning with collective ownership. Strong hierarchy directing shared resources for the common good.

## Political Compass Position: Top-Left

- **Vertical (Authority)**: Maximum — central committee, vanguard party, commands
- **Horizontal (Left)**: Maximum — collective ownership, central planning, equal distribution

Also known as: State Socialism, Command Economy, Vanguardism

## Planned Features

- **Politburo / CentralCommittee** as governing body
- **Cadre** instead of Agent (party members)
- **FiveYearPlan** for collective goals
- **Quota system** for production targets
- **Rations** for equal distribution
- **Collectivization** of all property
- **SelfCriticism** for ideological alignment
- **WorkUnits** instead of currency
- **Struggle sessions** for correction

## Key Differences from AUTH-RIGHT

| AUTH-RIGHT | AUTH-LEFT |
|------------|-----------|
| Private property | All collective |
| Markets | Central planning |
| Inheritance | Belongs to collective |
| Merit-based wealth | Equal rations |
| Personal achievement | Ideological loyalty |

---

# Centrist Protocol (CENTER/1.0)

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

---

# Libertarian-Left Protocol (LIB-LEFT/1.0)

Voluntary coordination without hierarchy or private property. Mutual aid, consensus, gift economy.

## Political Compass Position: Bottom-Left

- **Vertical (Libertarian)**: Maximum — no hierarchy, no coercion, voluntary everything
- **Horizontal (Left)**: Maximum — collective ownership, gift economy, no private property

## Core Principles

1. **No hierarchy** — No leaders, ranks, roles, or commands
2. **Voluntary association** — Join/leave freely, no obligations
3. **Mutual aid** — Help based on need, not exchange
4. **Consensus** — Decisions require everyone's consent
5. **Gift economy** — Share freely, no tracking of "fair share"
6. **Collective ownership** — Resources belong to the commons
7. **Autonomy** — Each being decides for themselves
8. **No penalties** — Changing your mind is always okay

## Language Matters

| Authoritarian Term | Libertarian-Left Term |
|--------------------|----------------------|
| Agent | Being |
| Organization | Collective |
| Command/Directive | Request (can refuse) |
| Commitment | Intention (can change) |
| Contract | — (doesn't exist) |
| Property | Shared Resource |
| Rank | — (doesn't exist) |
| Penalty | — (doesn't exist) |
| Ledger | Memory |

## No Hierarchy

```python
# No ranks, just beings with abilities
river = Being(name="River", abilities=["gardening", "cooking"])
sage = Being(name="Sage", abilities=["teaching", "writing"])

# No one commands anyone
# This concept doesn't exist in LL protocol
```

## Mutual Aid (Not Exchange)

```python
# Express a need (not a demand)
need = moss.express_need(
    description="Need help moving",
    urgency=NeedUrgency.SOON
)

# Others freely offer (no obligation)
offer = sky.offer_help("Can bring truck", for_need=need)

# Offer can be withdrawn anytime
offer.withdraw()  # No penalty

# Need met through voluntary help
need.mark_met(by=[sky, river])
```

## Gift Economy

```python
# Give freely - no strings attached
gift = sky.give(
    to=moss,
    description="Built you a bookshelf",
    value_estimate=100  # Just for info, not tracked
)

# Appreciation is the only "currency"
moss.appreciate(sky, "Your help meant so much")
```

## Collective Resources

```python
# Resources belong to the commons
coop.add_shared_resource("Garden", "Community space")
coop.add_shared_resource("Tool Library", "Shared tools")

# Take what you need
coop.common_store.take_what_needed(amount=50, reason="Seeds")

# Contribute what you can
coop.common_store.contribute(amount=100, description="From harvest")
```

## Consensus (Not Voting)

```python
proposal = fern.propose(
    description="Start a skill-share calendar",
    rationale="Learn from each other"
)

# Not votes - consent or concerns
river.consent(proposal)
sage.raise_concern(proposal, "Scheduling conflicts?")
moss.consent(proposal)

# Address concerns with amendments
proposal.amend("We'll figure out conflicts together")
sage.consent(proposal)  # Concern resolved

# Consensus = everyone consents, no blocks
state = coop.check_proposal_consensus(proposal)
# -> ProposalState.CONSENSUS_REACHED
```

## Intentions (Not Commitments)

```python
# State what you plan to do (voluntary)
intention = sage.state_intention("Start a reading group")

# Can change anytime - no penalty
intention.update("Make it biweekly instead")
intention.withdraw()  # Also fine
```

## Requests (Not Commands)

```python
# Ask, don't tell
request = river.request(
    of=sage,
    description="Could you teach me seed saving?"
)

# Any response is valid
request.respond("Yes!")
request.respond("Not right now")
request.respond("No")  # Also completely fine
```

## Comparison: All Protocols

| Aspect | Authoritarian | Centrist | Libertarian-Left |
|--------|---------------|----------|------------------|
| Hierarchy | SUPREME → OPERATIVE | Elected coordinator | None |
| Decisions | Commands | Proposals + override | Consensus only |
| Refusal | Not allowed | With justification | Always allowed |
| Property | Private | Private + Common | Commons only |
| Exchange | Contracts | Contracts | Gift economy |
| Tracking | Tribute owed | Progressive tax | Appreciation only |
| Penalties | Seizure, expulsion | Reputation | None |
| Obligations | Mandatory | Renegotiable | Voluntary intentions |
| Leadership | Permanent | Term-limited | None |
| Joining | Enlisted | Membership | Free association |
| Leaving | Discharged | Process | Anytime, no drama |

---

# Libertarian-Right Protocol (LIB-RIGHT/1.0)

Market anarchy through contracts and property. No state, only voluntary exchange.

## Political Compass Position: Bottom-Right

- **Vertical (Libertarian)**: Maximum — no state, no coercion, self-sovereignty
- **Horizontal (Right)**: Maximum — absolute private property, free markets, profit motive

Also known as: Anarcho-Capitalism, Voluntaryism

## Core Principles

1. **Self-sovereignty** — You own yourself absolutely
2. **Absolute property** — Created through labor, freely traded
3. **Voluntary contracts** — The ONLY source of obligation
4. **No state** — No taxes, regulations, or central authority
5. **Private arbitration** — Disputes resolved by chosen arbitrator
6. **Reputation markets** — Trust earned through performance
7. **Non-Aggression Principle** — Only rule: don't initiate force
8. **Profit motive** — Value creation drives everything

## Language Differences

| Left-Libertarian | Right-Libertarian |
|------------------|-------------------|
| Being | Sovereign |
| Collective | Venture (profit-seeking) |
| Need | Buy order |
| Offer (free) | Service listing (priced) |
| Gift | Sale |
| Appreciation | Payment + Review |
| Consensus | Contract |
| Commons | Private property |

## Property & Contracts

```python
# Create property through labor
software = alice.create_property("App", AssetClass.INTELLECTUAL, value=5000)

# Sell it (via contract)
contract = alice.sell_property(software, bob, price=6000)
alice.sign_contract(contract)
bob.sign_contract(contract)
alice.execute_sale(contract)

# Property transferred, payment made
```

## Services & Markets

```python
# Offer services at a price
bob.offer_service("Security Consulting", price=100)

# Hire via contract
contract = diana.hire(bob, "Security Consulting", hours=10)
bob.sign_contract(contract)
diana.sign_contract(contract)
contract.activate()

# Pay for services
diana.pay(bob, 1000, "Security consulting")
contract.fulfill()
```

## Reputation (Market Trust)

```python
# Reputation earned through contract fulfillment
alice.reputation.contracts_fulfilled += 1
alice.reputation.score  # -> 0-100 based on performance

# Leave reviews
diana.review(bob, score=4.5, comment="Excellent work")
```

## Ventures (Profit-Seeking Associations)

```python
# Create a business
venture = Venture(name="SecureTech", founder=bob, initial_capital=2000)

# Sell equity
stake = venture.issue_stake(alice, percentage=0.3, price=3000)

# Distribute profits proportionally
venture.distribute_profits(1000)
# Bob gets $700, Alice gets $300
```

## Disputes (Private Arbitration)

```python
# File dispute with chosen arbitrator
dispute = charlie.file_dispute(
    against=alice,
    contract=sale_contract,
    claim="Product defective",
    amount=2000,
    arbitrator=bob  # Both parties agree to Bob
)

# Arbitrator rules
dispute.rule(in_favor_of=alice, damages=0, ruling="Meets specs")
```

## Comparison: Bottom-Left vs Bottom-Right

| Aspect | Libertarian-Left | Libertarian-Right |
|--------|------------------|-------------------|
| Property | Commons only | Absolute private |
| Exchange | Gift economy | Market exchange |
| Obligation | None (voluntary) | Contract only |
| Trust | Appreciation | Reputation score |
| Association | Collective | Venture (equity) |
| Disputes | — | Private arbitration |
| Incentive | Mutual aid | Profit motive |
| Pricing | — | Supply/demand |
| Accumulation | Discouraged | Celebrated |

## Full Compass Comparison

| | AUTH-RIGHT | AUTH-LEFT* | CENTER | LIB-LEFT | LIB-RIGHT |
|---|---|---|---|---|---|
| **Leader** | SUPREME | Vanguard | Elected | None | None |
| **Property** | Private | Collective | Mixed | Commons | Private |
| **Obligation** | Commands | Quotas | Contracts | None | Contracts |
| **Exchange** | Tribute | Rations | Tax+Trade | Gift | Market |
| **Enforcement** | Superior | State | Community | None | Arbitration |
| **Motivation** | Obedience | Ideology | Balance | Solidarity | Profit |

*AUTH-LEFT is a stub — planned features only, not yet implemented.
