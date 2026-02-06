"""
Centrist Protocol
=================

Balanced coordination: hierarchy with accountability, markets with safety nets.
Blends authority and autonomy, private and common property.

Political Compass Position: Center
- Vertical: Moderate authority (elected leaders, term limits, accountability)
- Horizontal: Mixed economy (private property + common pool + redistribution)

Version: CP-Center/1.0
"""

from typing import Optional, List, Dict, Set, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time


# =============================================================================
# EXCEPTIONS
# =============================================================================

class ProtocolError(Exception):
    """Base exception for protocol violations."""
    pass


class QuorumError(ProtocolError):
    """Raised when quorum not met for decision."""
    pass


class TermLimitError(ProtocolError):
    """Raised when leader exceeds term limit."""
    pass


class FairnessError(ProtocolError):
    """Raised when action violates fairness constraints."""
    pass


# =============================================================================
# ENUMS
# =============================================================================

class Role(Enum):
    """Roles are elected/assigned, not permanent ranks."""
    COORDINATOR = 3      # Elected leader, term-limited
    DELEGATE = 2         # Appointed for specific domain
    MEMBER = 1           # Full participant
    OBSERVER = 0         # Can watch, limited participation


class DecisionMethod(Enum):
    CONSENSUS = "consensus"          # All must agree
    SUPERMAJORITY = "supermajority"  # 2/3 must agree
    MAJORITY = "majority"            # >50% must agree
    DELEGATE = "delegate"            # Designated authority decides
    COORDINATOR = "coordinator"      # Leader decides (can be overridden)


class ProposalStatus(Enum):
    OPEN = "open"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"
    OVERRIDDEN = "overridden"        # Coordinator decision overridden by vote


class DirectiveStatus(Enum):
    ISSUED = "issued"
    ACCEPTED = "accepted"
    NEGOTIATING = "negotiating"      # Target is negotiating terms
    IN_PROGRESS = "in_progress"
    COMPLETE = "complete"
    REFUSED = "refused"              # Allowed with justification
    OVERRIDDEN = "overridden"        # Group overrode the directive


class CommitmentStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    FULFILLED = "fulfilled"
    RELEASED = "released"            # Allowed with consent
    RENEGOTIATED = "renegotiated"    # Terms changed by agreement
    VIOLATED = "violated"


class AssetType(Enum):
    PRIVATE = "private"              # Owned by individual
    COMMON = "common"                # Shared pool
    PUBLIC = "public"                # Community infrastructure


class VoteType(Enum):
    SUPPORT = "support"
    OPPOSE = "oppose"
    ABSTAIN = "abstain"


# =============================================================================
# GOVERNANCE
# =============================================================================

@dataclass
class Term:
    """Leadership term with limits."""
    holder: 'Agent'
    role: Role
    started_at: int
    ends_at: int
    renewable: bool = True
    times_renewed: int = 0
    max_renewals: int = 2            # Can only be re-elected twice

    def is_active(self) -> bool:
        return time.time() < self.ends_at

    def can_renew(self) -> bool:
        return self.renewable and self.times_renewed < self.max_renewals


@dataclass
class Vote:
    """Individual vote on a proposal or decision."""
    voter: 'Agent'
    vote_type: VoteType
    reason: str = None
    timestamp: int = field(default_factory=lambda: int(time.time()))


@dataclass
class Election:
    """Election for a role."""
    role: Role
    candidates: List['Agent']
    votes: Dict[str, List[Vote]] = field(default_factory=dict)  # candidate_id -> votes
    status: str = "open"             # "open" | "closed"
    winner: 'Agent' = None
    term_duration: int = 86400 * 30  # 30 days default

    def cast_vote(self, voter: 'Agent', candidate: 'Agent') -> None:
        if candidate.id not in self.votes:
            self.votes[candidate.id] = []
        self.votes[candidate.id].append(Vote(voter=voter, vote_type=VoteType.SUPPORT))

    def tally(self) -> 'Agent':
        """Count votes and determine winner."""
        if not self.votes:
            return None
        winner_id = max(self.votes.keys(), key=lambda k: len(self.votes[k]))
        for candidate in self.candidates:
            if candidate.id == winner_id:
                self.winner = candidate
                self.status = "closed"
                return candidate
        return None


# =============================================================================
# ECONOMICS
# =============================================================================

@dataclass
class Asset:
    """Property with ownership type."""
    id: str
    name: str
    value: float
    asset_type: AssetType
    owner: 'Agent' = None            # None if common/public
    community: 'Community' = None    # For common/public assets


@dataclass
class CommonPool:
    """Shared resources managed collectively."""
    assets: List[Asset] = field(default_factory=list)
    currency: float = 0.0

    @property
    def total_value(self) -> float:
        return self.currency + sum(a.value for a in self.assets)

    def contribute(self, amount: float, contributor: 'Agent') -> None:
        """Agent contributes to common pool."""
        self.currency += amount

    def allocate(self, amount: float, recipient: 'Agent', reason: str) -> bool:
        """Allocate from common pool (requires approval)."""
        if amount <= self.currency:
            self.currency -= amount
            recipient.currency += amount
            return True
        return False


@dataclass
class TaxPolicy:
    """Progressive taxation for redistribution."""
    brackets: List[Tuple[float, float]]  # [(threshold, rate), ...]

    def calculate_tax(self, income: float) -> float:
        """Calculate progressive tax."""
        tax = 0.0
        remaining = income
        prev_threshold = 0

        for threshold, rate in sorted(self.brackets):
            taxable = min(remaining, threshold - prev_threshold)
            if taxable > 0:
                tax += taxable * rate
                remaining -= taxable
            prev_threshold = threshold

        # Anything above highest bracket
        if remaining > 0 and self.brackets:
            tax += remaining * self.brackets[-1][1]

        return tax


@dataclass
class SafetyNet:
    """Minimum resource guarantee."""
    minimum_currency: float = 100.0
    minimum_assets: int = 0

    def needs_support(self, agent: 'Agent') -> bool:
        return agent.currency < self.minimum_currency

    def calculate_support(self, agent: 'Agent') -> float:
        return max(0, self.minimum_currency - agent.currency)


# =============================================================================
# PROPOSALS & DIRECTIVES
# =============================================================================

@dataclass
class Proposal:
    """Democratic proposal for collective decision."""
    id: str
    proposer: 'Agent'
    action: str
    rationale: str
    votes: List[Vote] = field(default_factory=list)
    status: ProposalStatus = ProposalStatus.OPEN
    method: DecisionMethod = DecisionMethod.MAJORITY
    deadline: int = None
    created_at: int = field(default_factory=lambda: int(time.time()))

    def vote(self, agent: 'Agent', vote_type: VoteType, reason: str = None) -> None:
        # Remove any previous vote by this agent
        self.votes = [v for v in self.votes if v.voter.id != agent.id]
        self.votes.append(Vote(voter=agent, vote_type=vote_type, reason=reason))

    def tally(self, total_members: int) -> Tuple[int, int, int]:
        """Return (support, oppose, abstain) counts."""
        support = sum(1 for v in self.votes if v.vote_type == VoteType.SUPPORT)
        oppose = sum(1 for v in self.votes if v.vote_type == VoteType.OPPOSE)
        abstain = sum(1 for v in self.votes if v.vote_type == VoteType.ABSTAIN)
        return support, oppose, abstain

    def resolve(self, total_members: int) -> ProposalStatus:
        """Resolve proposal based on decision method."""
        support, oppose, abstain = self.tally(total_members)
        participating = support + oppose

        if participating == 0:
            self.status = ProposalStatus.REJECTED
            return self.status

        support_ratio = support / participating

        if self.method == DecisionMethod.CONSENSUS:
            passed = oppose == 0 and support == total_members
        elif self.method == DecisionMethod.SUPERMAJORITY:
            passed = support_ratio >= 2/3
        elif self.method == DecisionMethod.MAJORITY:
            passed = support_ratio > 0.5
        else:
            passed = support > oppose

        self.status = ProposalStatus.ACCEPTED if passed else ProposalStatus.REJECTED
        return self.status


@dataclass
class Directive:
    """
    Direction from coordinator/delegate. Can be negotiated or refused.
    Subject to democratic override.
    """
    id: str
    issuer: 'Agent'
    target: 'Agent'
    task: str
    deadline: int
    constraints: List[str] = field(default_factory=list)
    status: DirectiveStatus = DirectiveStatus.ISSUED
    negotiation_notes: List[str] = field(default_factory=list)
    refusal_reason: str = None
    override_proposal: Proposal = None

    def accept(self) -> None:
        if self.status in [DirectiveStatus.ISSUED, DirectiveStatus.NEGOTIATING]:
            self.status = DirectiveStatus.ACCEPTED

    def negotiate(self, counter_proposal: str) -> None:
        """Target can negotiate terms."""
        self.status = DirectiveStatus.NEGOTIATING
        self.negotiation_notes.append(counter_proposal)

    def refuse(self, reason: str) -> None:
        """Target can refuse with justification (logged)."""
        self.status = DirectiveStatus.REFUSED
        self.refusal_reason = reason

    def complete(self, outcome: str = None) -> None:
        self.status = DirectiveStatus.COMPLETE


@dataclass
class Feedback:
    """Upward feedback from any member."""
    sender: 'Agent'
    recipient: 'Agent'              # Usually coordinator
    content: str
    feedback_type: str              # "suggestion" | "concern" | "praise" | "complaint"
    urgency: str = "normal"         # "low" | "normal" | "high" | "urgent"
    status: str = "pending"         # "pending" | "acknowledged" | "addressed"
    response: str = None
    created_at: int = field(default_factory=lambda: int(time.time()))


# =============================================================================
# COMMITMENT
# =============================================================================

@dataclass
class Commitment:
    """Binding but renegotiable promise."""
    id: str
    debtor: 'Agent'
    creditor: 'Agent'
    action: str
    deadline: int
    status: CommitmentStatus = CommitmentStatus.ACTIVE
    renegotiation_count: int = 0
    max_renegotiations: int = 2

    def fulfill(self) -> None:
        self.status = CommitmentStatus.FULFILLED

    def request_release(self, reason: str) -> bool:
        """Request release - creditor can consent."""
        # Returns True if release allowed
        return True  # Placeholder - creditor decides

    def release(self) -> None:
        self.status = CommitmentStatus.RELEASED

    def renegotiate(self, new_deadline: int, new_action: str = None) -> bool:
        """Renegotiate terms if both parties agree."""
        if self.renegotiation_count >= self.max_renegotiations:
            return False
        self.deadline = new_deadline
        if new_action:
            self.action = new_action
        self.renegotiation_count += 1
        self.status = CommitmentStatus.RENEGOTIATED
        return True


# =============================================================================
# AGENT
# =============================================================================

class Agent:
    """
    Participant with voice and autonomy.
    Can propose, vote, give feedback, negotiate, and refuse (with justification).
    """

    def __init__(self, id: str, capabilities: List[str] = None):
        self.id = id
        self.capabilities = capabilities or []
        self.role: Role = Role.MEMBER
        self.community: 'Community' = None
        self.current_term: Term = None

        # Economic
        self.currency: float = 0.0
        self.assets: List[Asset] = []
        self.commitments: List[Commitment] = []

        # Participation
        self.proposals: List[Proposal] = []
        self.feedback_given: List[Feedback] = []
        self.feedback_received: List[Feedback] = []

        # Reputation (affects influence, not survival)
        self.reputation: float = 50.0   # 0-100 scale

    @property
    def net_worth(self) -> float:
        private_assets = sum(a.value for a in self.assets if a.asset_type == AssetType.PRIVATE)
        return self.currency + private_assets

    def propose(self, action: str, rationale: str,
                method: DecisionMethod = DecisionMethod.MAJORITY) -> Proposal:
        """Any member can propose."""
        proposal = Proposal(
            id=f"PROP-{int(time.time())}-{self.id}",
            proposer=self,
            action=action,
            rationale=rationale,
            method=method
        )
        self.proposals.append(proposal)
        if self.community:
            self.community.proposals.append(proposal)
        return proposal

    def vote(self, proposal: Proposal, vote_type: VoteType, reason: str = None) -> None:
        """Vote on a proposal."""
        proposal.vote(self, vote_type, reason)

    def give_feedback(self, to: 'Agent', content: str,
                      feedback_type: str = "suggestion", urgency: str = "normal") -> Feedback:
        """Give feedback to anyone (including coordinator)."""
        feedback = Feedback(
            sender=self,
            recipient=to,
            content=content,
            feedback_type=feedback_type,
            urgency=urgency
        )
        self.feedback_given.append(feedback)
        to.feedback_received.append(feedback)
        if self.community:
            self.community.feedback.append(feedback)
        return feedback

    def direct(self, target: 'Agent', task: str, deadline: int,
               constraints: List[str] = None) -> Directive:
        """Issue directive (if coordinator/delegate). Target can negotiate/refuse."""
        if self.role.value < Role.DELEGATE.value:
            raise ProtocolError(f"{self.id} is not authorized to issue directives")

        directive = Directive(
            id=f"DIR-{int(time.time())}-{self.id}-{target.id}",
            issuer=self,
            target=target,
            task=task,
            deadline=deadline,
            constraints=constraints or []
        )
        if self.community:
            self.community.directives.append(directive)
        return directive

    def commit(self, action: str, deadline: int, creditor: 'Agent') -> Commitment:
        """Make a commitment (can be renegotiated)."""
        commitment = Commitment(
            id=f"CMT-{int(time.time())}-{self.id}",
            debtor=self,
            creditor=creditor,
            action=action,
            deadline=deadline
        )
        self.commitments.append(commitment)
        if self.community:
            self.community.commitments.append(commitment)
        return commitment

    def request_override(self, directive: Directive, reason: str) -> Proposal:
        """Request community override of a directive."""
        proposal = self.propose(
            action=f"Override directive: {directive.task}",
            rationale=reason,
            method=DecisionMethod.SUPERMAJORITY
        )
        directive.override_proposal = proposal
        return proposal

    def pay_tax(self, income: float) -> float:
        """Pay progressive tax on income."""
        if not self.community:
            return 0
        tax = self.community.tax_policy.calculate_tax(income)
        actual_tax = min(tax, self.currency)
        self.currency -= actual_tax
        self.community.common_pool.contribute(actual_tax, self)
        return actual_tax

    def respond_to_feedback(self, feedback: Feedback, response: str) -> None:
        """Respond to received feedback."""
        feedback.status = "addressed"
        feedback.response = response


# =============================================================================
# COMMUNITY
# =============================================================================

class Community:
    """
    Self-governing group with elected leadership and mixed economy.
    """

    def __init__(self, id: str, name: str):
        self.id = id
        self.name = name
        self.members: Set[Agent] = set()
        self.coordinator: Agent = None
        self.delegates: Dict[str, Agent] = {}  # domain -> delegate

        # Governance
        self.proposals: List[Proposal] = []
        self.directives: List[Directive] = []
        self.elections: List[Election] = []
        self.terms: List[Term] = []

        # Economics
        self.common_pool: CommonPool = CommonPool()
        self.tax_policy: TaxPolicy = TaxPolicy(brackets=[
            (100, 0.0),    # 0% on first 100
            (500, 0.1),    # 10% on 100-500
            (1000, 0.2),   # 20% on 500-1000
            (5000, 0.3),   # 30% on 1000-5000
        ])
        self.safety_net: SafetyNet = SafetyNet(minimum_currency=100)

        # Records
        self.commitments: List[Commitment] = []
        self.feedback: List[Feedback] = []
        self.ledger: List[Dict] = []

    def add_member(self, agent: Agent, initial_grant: float = 100) -> None:
        """Add member with initial grant from common pool."""
        agent.community = self
        agent.role = Role.MEMBER
        self.members.add(agent)

        # Initial grant from common pool
        if initial_grant > 0:
            self.common_pool.allocate(initial_grant, agent, "initial_membership_grant")

        self._log("MEMBER_JOINED", agent=agent.id, grant=initial_grant)

    def remove_member(self, agent: Agent, reason: str) -> None:
        """Remove member (voluntary or voted out)."""
        self.members.discard(agent)
        agent.community = None

        # Private assets stay with agent, but lose access to common
        self._log("MEMBER_LEFT", agent=agent.id, reason=reason)

    def hold_election(self, role: Role, candidates: List[Agent],
                      term_duration: int = 86400 * 30) -> Election:
        """Hold election for a role."""
        election = Election(
            role=role,
            candidates=candidates,
            term_duration=term_duration
        )
        self.elections.append(election)
        self._log("ELECTION_STARTED", role=role.name,
                  candidates=[c.id for c in candidates])
        return election

    def conclude_election(self, election: Election) -> Agent:
        """Conclude election and install winner."""
        winner = election.tally()
        if not winner:
            return None

        # Create term
        term = Term(
            holder=winner,
            role=election.role,
            started_at=int(time.time()),
            ends_at=int(time.time()) + election.term_duration
        )
        self.terms.append(term)
        winner.current_term = term
        winner.role = election.role

        if election.role == Role.COORDINATOR:
            self.coordinator = winner

        self._log("ELECTION_CONCLUDED", role=election.role.name,
                  winner=winner.id, term_ends=term.ends_at)
        return winner

    def appoint_delegate(self, agent: Agent, domain: str, by: Agent = None) -> None:
        """Coordinator appoints delegate for domain."""
        by = by or self.coordinator
        if not by or by.role != Role.COORDINATOR:
            raise ProtocolError("Only coordinator can appoint delegates")

        agent.role = Role.DELEGATE
        self.delegates[domain] = agent

        term = Term(
            holder=agent,
            role=Role.DELEGATE,
            started_at=int(time.time()),
            ends_at=int(time.time()) + 86400 * 30,  # 30 days
            renewable=True
        )
        agent.current_term = term
        self.terms.append(term)

        self._log("DELEGATE_APPOINTED", agent=agent.id, domain=domain, by=by.id)

    def override_directive(self, directive: Directive) -> bool:
        """Community votes to override a directive."""
        if not directive.override_proposal:
            return False

        result = directive.override_proposal.resolve(len(self.members))
        if result == ProposalStatus.ACCEPTED:
            directive.status = DirectiveStatus.OVERRIDDEN
            self._log("DIRECTIVE_OVERRIDDEN", directive=directive.id,
                      task=directive.task)
            return True
        return False

    def apply_safety_net(self) -> List[Tuple[Agent, float]]:
        """Distribute from common pool to those below minimum."""
        distributions = []
        for agent in self.members:
            if self.safety_net.needs_support(agent):
                support = self.safety_net.calculate_support(agent)
                if self.common_pool.allocate(support, agent, "safety_net"):
                    distributions.append((agent, support))
                    self._log("SAFETY_NET_DISTRIBUTION", agent=agent.id,
                              amount=support)
        return distributions

    def collect_taxes(self, income_reports: Dict[Agent, float]) -> float:
        """Collect progressive taxes from income."""
        total_collected = 0
        for agent, income in income_reports.items():
            tax = agent.pay_tax(income)
            total_collected += tax
            self._log("TAX_COLLECTED", agent=agent.id, income=income, tax=tax)
        return total_collected

    def check_term_limits(self) -> List[Agent]:
        """Check for expired terms."""
        expired = []
        for term in self.terms:
            if not term.is_active() and term.holder.role.value >= Role.DELEGATE.value:
                expired.append(term.holder)
                term.holder.role = Role.MEMBER
                term.holder.current_term = None

                if term.holder == self.coordinator:
                    self.coordinator = None

                self._log("TERM_EXPIRED", agent=term.holder.id, role=term.role.name)
        return expired

    def fairness_check(self, action: str, agent: Agent) -> bool:
        """Check if action violates fairness constraints."""
        # Example: prevent excessive wealth accumulation
        max_wealth_ratio = 10  # No one can have >10x the median
        if not self.members:
            return True

        wealths = sorted([m.net_worth for m in self.members])
        median = wealths[len(wealths) // 2] or 1

        if agent.net_worth > median * max_wealth_ratio:
            return False
        return True

    def community_stats(self) -> Dict:
        """Get community statistics."""
        wealths = [m.net_worth for m in self.members]
        return {
            "member_count": len(self.members),
            "coordinator": self.coordinator.id if self.coordinator else None,
            "delegates": list(self.delegates.keys()),
            "common_pool": self.common_pool.total_value,
            "total_private_wealth": sum(wealths),
            "median_wealth": sorted(wealths)[len(wealths)//2] if wealths else 0,
            "wealth_gap": max(wealths) / (min(wealths) or 1) if wealths else 0,
            "pending_proposals": sum(1 for p in self.proposals if p.status == ProposalStatus.OPEN),
            "pending_feedback": sum(1 for f in self.feedback if f.status == "pending"),
        }

    def _log(self, event: str, **data) -> None:
        """Append to ledger."""
        self.ledger.append({
            "event": event,
            "timestamp": int(time.time()),
            **data
        })


# =============================================================================
# EXAMPLE
# =============================================================================

def example():
    """Demonstration of centrist protocol."""
    import json

    print("=" * 60)
    print("CENTRIST PROTOCOL - BALANCED GOVERNANCE DEMONSTRATION")
    print("=" * 60)

    # Create community with common pool
    community = Community(id="center-coop", name="Balanced Cooperative")
    community.common_pool.currency = 5000  # Seed the common pool

    print(f"\n1. COMMUNITY CREATED")
    print(f"   Common pool: ${community.common_pool.currency}")

    # Create members (not ranks - just capabilities)
    alice = Agent(id="alice", capabilities=["leadership", "strategy"])
    bob = Agent(id="bob", capabilities=["technical", "building"])
    charlie = Agent(id="charlie", capabilities=["operations", "logistics"])
    diana = Agent(id="diana", capabilities=["finance", "analysis"])
    eve = Agent(id="eve", capabilities=["outreach", "communication"])

    for agent in [alice, bob, charlie, diana, eve]:
        community.add_member(agent, initial_grant=100)

    print(f"\n2. MEMBERS JOINED (5 total)")
    print(f"   Each received: $100 initial grant")
    print(f"   Common pool remaining: ${community.common_pool.currency}")

    # Hold election for coordinator
    election = community.hold_election(
        role=Role.COORDINATOR,
        candidates=[alice, bob],
        term_duration=86400 * 30  # 30 days
    )

    # Members vote in election
    election.cast_vote(charlie, alice)
    election.cast_vote(diana, alice)
    election.cast_vote(eve, bob)
    election.cast_vote(alice, alice)  # Alice votes for herself
    election.cast_vote(bob, bob)      # Bob votes for himself

    winner = community.conclude_election(election)
    print(f"\n3. ELECTION HELD")
    print(f"   Candidates: alice, bob")
    print(f"   Winner: {winner.id}")
    print(f"   Term ends: {winner.current_term.ends_at}")

    # Coordinator appoints delegate
    community.appoint_delegate(diana, domain="finance")
    print(f"\n4. DELEGATE APPOINTED")
    print(f"   {diana.id} -> finance delegate")

    # Member proposes something
    proposal = charlie.propose(
        action="Invest 1000 from common pool in new equipment",
        rationale="Will increase productivity for all members",
        method=DecisionMethod.MAJORITY
    )

    print(f"\n5. PROPOSAL SUBMITTED")
    print(f"   By: {proposal.proposer.id}")
    print(f"   Action: {proposal.action}")

    # Members vote on proposal
    alice.vote(proposal, VoteType.SUPPORT, "Good investment")
    bob.vote(proposal, VoteType.SUPPORT, "Agree")
    diana.vote(proposal, VoteType.OPPOSE, "Too risky")
    eve.vote(proposal, VoteType.ABSTAIN)

    result = proposal.resolve(len(community.members))
    support, oppose, abstain = proposal.tally(len(community.members))
    print(f"\n6. PROPOSAL RESOLVED: {result.value}")
    print(f"   Support: {support}, Oppose: {oppose}, Abstain: {abstain}")

    # Coordinator issues directive (can be negotiated)
    directive = alice.direct(
        target=bob,
        task="Lead the equipment installation",
        deadline=int(time.time()) + 86400 * 7
    )

    print(f"\n7. DIRECTIVE ISSUED")
    print(f"   From: {directive.issuer.id} (coordinator)")
    print(f"   To: {directive.target.id}")
    print(f"   Task: {directive.task}")

    # Bob negotiates
    directive.negotiate("Need 2 helpers and extended deadline")
    print(f"\n8. DIRECTIVE NEGOTIATED")
    print(f"   Counter: {directive.negotiation_notes[-1]}")

    # Alice accepts negotiation
    directive.accept()
    print(f"   Status: {directive.status.value}")

    # Member gives feedback to coordinator
    feedback = eve.give_feedback(
        to=alice,
        content="Communication about decisions could be more frequent",
        feedback_type="suggestion",
        urgency="normal"
    )

    print(f"\n9. FEEDBACK GIVEN")
    print(f"   From: {feedback.sender.id}")
    print(f"   To: {feedback.recipient.id}")
    print(f"   Type: {feedback.feedback_type}")

    # Coordinator responds
    alice.respond_to_feedback(feedback, "Will send weekly updates")
    print(f"   Response: {feedback.response}")

    # Commitment with renegotiation
    commitment = bob.commit(
        action="Complete installation by deadline",
        deadline=int(time.time()) + 86400 * 7,
        creditor=alice
    )

    print(f"\n10. COMMITMENT MADE")
    print(f"    By: {commitment.debtor.id}")
    print(f"    Action: {commitment.action}")

    # Bob needs to renegotiate
    success = commitment.renegotiate(
        new_deadline=int(time.time()) + 86400 * 10,
        new_action="Complete installation with extended timeline"
    )
    print(f"\n11. COMMITMENT RENEGOTIATED: {success}")
    print(f"    New action: {commitment.action}")
    print(f"    Renegotiations used: {commitment.renegotiation_count}/{commitment.max_renegotiations}")

    # Income and progressive taxation
    income_reports = {
        alice: 500,
        bob: 300,
        charlie: 200,
        diana: 800,
        eve: 150
    }

    # Add income to agents
    for agent, income in income_reports.items():
        agent.currency += income

    total_tax = community.collect_taxes(income_reports)
    print(f"\n12. TAXES COLLECTED (progressive)")
    print(f"    Total collected: ${total_tax:.2f}")
    print(f"    Common pool now: ${community.common_pool.currency:.2f}")

    # Safety net distribution
    # Make one agent poor to demonstrate
    eve.currency = 50
    distributions = community.apply_safety_net()
    print(f"\n13. SAFETY NET APPLIED")
    for agent, amount in distributions:
        print(f"    {agent.id} received ${amount:.2f}")

    # Stats
    stats = community.community_stats()
    print(f"\n14. COMMUNITY STATISTICS")
    print(json.dumps(stats, indent=2))

    # Democratic override example
    unpopular_directive = alice.direct(
        target=charlie,
        task="Work weekends for a month",
        deadline=int(time.time()) + 86400 * 30
    )

    override_proposal = charlie.request_override(
        unpopular_directive,
        reason="Violates work-life balance principles"
    )

    # Community votes to override
    bob.vote(override_proposal, VoteType.SUPPORT, "Unfair directive")
    diana.vote(override_proposal, VoteType.SUPPORT, "Agree")
    eve.vote(override_proposal, VoteType.SUPPORT, "Too demanding")
    alice.vote(override_proposal, VoteType.OPPOSE, "Necessary for project")

    override_proposal.resolve(len(community.members))
    community.override_directive(unpopular_directive)

    print(f"\n15. DIRECTIVE OVERRIDE VOTE")
    print(f"    Directive: {unpopular_directive.task}")
    print(f"    Override result: {unpopular_directive.status.value}")

    print(f"\n16. LEDGER: {len(community.ledger)} entries")
    for entry in community.ledger[-3:]:
        print(f"    {entry['event']}")


if __name__ == "__main__":
    example()
