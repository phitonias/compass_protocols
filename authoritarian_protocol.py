"""
Authoritarian Protocol
======================

Strict top-down command-and-control coordination.
No proposals, no feedback, no negotiation.

Right-Authoritarian model:
- Strong hierarchy with absolute authority
- Private property and ownership rights
- Merit-based advancement (performance → promotion)
- Tribute flows upward, privileges flow downward
- Contracts enforced by authority
- Inheritance of rank and property

Version: AUTH-RIGHT/1.1
"""

from typing import Optional, List, Dict, Set, Any
from dataclasses import dataclass, field
from enum import Enum
import time


# =============================================================================
# EXCEPTIONS
# =============================================================================

class ProtocolError(Exception):
    """Base exception for protocol violations."""
    pass


class ChainOfCommandError(ProtocolError):
    """Raised when command bypasses the chain."""
    pass


class InsubordinationError(ProtocolError):
    """Raised when a subordinate refuses or questions a command."""
    pass


class ViolationError(ProtocolError):
    """Raised when a commitment is violated."""
    pass


# =============================================================================
# ENUMS
# =============================================================================

class Rank(Enum):
    """Strict hierarchy. Higher rank commands lower."""
    SUPREME = 4      # Ultimate authority, no superior
    COMMANDER = 3    # Commands multiple units
    OFFICER = 2      # Commands a unit
    OPERATIVE = 1    # Executes commands
    # No PEER rank - everyone has a place in the hierarchy


class CommandStatus(Enum):
    ISSUED = "issued"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    COMPLETE = "complete"
    FAILED = "failed"          # Triggers penalty


class CommitmentStatus(Enum):
    ACTIVE = "active"
    FULFILLED = "fulfilled"
    VIOLATED = "violated"      # Triggers penalty


class AgentStatus(Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"    # Temporary removal
    EXPELLED = "expelled"      # Permanent removal


class PenaltyType(Enum):
    WARNING = "warning"
    TRUST_REDUCTION = "trust_reduction"
    SUSPENSION = "suspension"
    EXPULSION = "expulsion"
    ASSET_SEIZURE = "asset_seizure"        # Confiscate property
    DEMOTION = "demotion"                  # Reduce rank


class ContractStatus(Enum):
    PENDING = "pending"          # Awaiting authority approval
    ACTIVE = "active"            # Approved and in force
    FULFILLED = "fulfilled"
    BREACHED = "breached"        # Triggers penalty
    VOIDED = "voided"            # Cancelled by authority


class AssetType(Enum):
    CURRENCY = "currency"        # Fungible value
    RESOURCE = "resource"        # Consumable
    PROPERTY = "property"        # Durable, can generate value
    PRIVILEGE = "privilege"      # Special rights granted by rank


# =============================================================================
# PROPERTY & ECONOMICS
# =============================================================================

@dataclass
class Asset:
    """Owned property. All assets ultimately belong to SUPREME."""
    id: str
    type: AssetType
    name: str
    value: float                           # In standard currency units
    owner: 'Agent' = None
    granted_by: 'Agent' = None             # Authority who granted ownership
    transferable: bool = True              # Can be traded/inherited
    revocable: bool = True                 # Can authority reclaim it


@dataclass
class Privilege:
    """Special right granted by rank. Higher ranks get more."""
    name: str
    min_rank: 'Rank' = None                # Minimum rank to hold
    granted_to: 'Agent' = None             # Specific grant
    description: str = ""


# Default privileges by rank
RANK_PRIVILEGES = {
    Rank.SUPREME: [
        "absolute_authority",       # Override any decision
        "create_currency",          # Mint new assets
        "grant_rank",               # Promote anyone
        "seize_assets",             # Take any property
        "execute_justice",          # Apply any penalty
    ],
    Rank.COMMANDER: [
        "local_authority",          # Command within unit
        "collect_tribute",          # Tax subordinates
        "grant_assets",             # Distribute to subordinates
        "recommend_promotion",      # Suggest rank changes
        "enforce_contracts",        # Settle disputes in unit
    ],
    Rank.OFFICER: [
        "supervise",                # Direct oversight
        "collect_tribute",          # Tax subordinates
        "witness_contracts",        # Validate agreements
        "recommend_promotion",
    ],
    Rank.OPERATIVE: [
        "labor",                    # Perform work
        "hold_property",            # Own assets (limited)
        "enter_contracts",          # Make agreements (needs approval)
    ],
}


@dataclass
class Contract:
    """
    Binding agreement between agents. Must be approved by mutual superior.

    Contracts enable:
    - Trade of assets
    - Service agreements
    - Debt obligations
    """
    id: str
    party_a: 'Agent'
    party_b: 'Agent'
    terms: str                             # What each party must do
    value: float = 0                       # Consideration amount
    assets_from_a: List[Asset] = None      # Assets A transfers to B
    assets_from_b: List[Asset] = None      # Assets B transfers to A
    deadline: int = None                   # When performance due
    status: ContractStatus = ContractStatus.PENDING
    approved_by: 'Agent' = None            # Authority who approved
    created_at: int = field(default_factory=lambda: int(time.time()))

    def approve(self, authority: 'Agent') -> None:
        """Authority approves the contract."""
        self.approved_by = authority
        self.status = ContractStatus.ACTIVE
        # Transfer assets
        if self.assets_from_a:
            for asset in self.assets_from_a:
                if asset in self.party_a.assets:
                    self.party_a.assets.remove(asset)
                asset.owner = self.party_b
                self.party_b.assets.append(asset)
        if self.assets_from_b:
            for asset in self.assets_from_b:
                if asset in self.party_b.assets:
                    self.party_b.assets.remove(asset)
                asset.owner = self.party_a
                self.party_a.assets.append(asset)

    def fulfill(self) -> None:
        if self.status != ContractStatus.ACTIVE:
            raise ProtocolError("Can only fulfill ACTIVE contracts")
        self.status = ContractStatus.FULFILLED

    def breach(self, by: 'Agent', reason: str) -> None:
        self.status = ContractStatus.BREACHED
        # Penalty applied by Regiment

    def void(self, authority: 'Agent') -> None:
        """Authority cancels contract. Assets revert."""
        self.status = ContractStatus.VOIDED
        # Revert asset transfers
        if self.assets_from_a:
            for asset in self.assets_from_a:
                asset.owner = self.party_a
        if self.assets_from_b:
            for asset in self.assets_from_b:
                asset.owner = self.party_b


@dataclass
class Tribute:
    """Regular payment from subordinate to superior."""
    payer: 'Agent'
    recipient: 'Agent'
    amount: float
    frequency: str = "per_command"         # "per_command" | "periodic" | "percentage"
    rate: float = 0.1                      # 10% default tribute rate
    collected: float = 0                   # Total collected


@dataclass
class MeritRecord:
    """Track performance for promotion consideration."""
    agent: 'Agent'
    commands_completed: int = 0
    commands_failed: int = 0
    contracts_fulfilled: int = 0
    contracts_breached: int = 0
    tribute_paid: float = 0
    assets_accumulated: float = 0
    commendations: List[str] = field(default_factory=list)
    demerits: List[str] = field(default_factory=list)

    @property
    def score(self) -> float:
        """Calculate merit score."""
        positive = (
            self.commands_completed * 10 +
            self.contracts_fulfilled * 5 +
            self.tribute_paid * 0.1 +
            len(self.commendations) * 20
        )
        negative = (
            self.commands_failed * 25 +
            self.contracts_breached * 15 +
            len(self.demerits) * 20
        )
        return positive - negative


# =============================================================================
# CORE TYPES
# =============================================================================

@dataclass
class Penalty:
    """Consequence for violation."""
    type: PenaltyType
    reason: str
    issued_at: int = field(default_factory=lambda: int(time.time()))
    issued_by: 'Agent' = None
    duration: int = None       # For suspension (seconds)


@dataclass
class Commitment:
    """Binding obligation. Automatically created from commands."""
    id: str
    debtor: 'Agent'
    action: str
    deadline: int              # Unix timestamp
    status: CommitmentStatus = CommitmentStatus.ACTIVE
    source_command: 'Command' = None

    def fulfill(self) -> None:
        """Mark as fulfilled. Only valid if deadline not passed."""
        if self.deadline_passed() and self.status == CommitmentStatus.ACTIVE:
            raise ViolationError("Cannot fulfill after deadline")
        self.status = CommitmentStatus.FULFILLED

    def check_violation(self) -> bool:
        """Check if commitment is violated. Auto-updates status."""
        if self.deadline_passed() and self.status == CommitmentStatus.ACTIVE:
            self.status = CommitmentStatus.VIOLATED
            return True
        return self.status == CommitmentStatus.VIOLATED

    def deadline_passed(self) -> bool:
        return time.time() > self.deadline


# =============================================================================
# COMMAND
# =============================================================================

class Command:
    """
    Directive from superior to subordinate.

    - Must flow through chain of command (no skip-level)
    - Automatically creates binding commitment
    - Failure triggers penalty
    """

    def __init__(self, task: str, deadline: int, constraints: List[str] = None):
        self.id: str = None                    # Set on issue
        self.task = task
        self.deadline = deadline               # Unix timestamp
        self.constraints = constraints or []
        self.issuer: 'Agent' = None
        self.target: 'Agent' = None
        self.status = CommandStatus.ISSUED
        self.commitment: Commitment = None     # Auto-created on issue
        self.issued_at: int = None

    def acknowledge(self) -> None:
        """Target acknowledges receipt. Required before execution."""
        if self.status != CommandStatus.ISSUED:
            raise ProtocolError("Can only acknowledge ISSUED commands")
        self.status = CommandStatus.ACKNOWLEDGED

    def begin(self) -> None:
        """Mark execution started."""
        if self.status != CommandStatus.ACKNOWLEDGED:
            raise ProtocolError("Must acknowledge before beginning")
        self.status = CommandStatus.IN_PROGRESS

    def complete(self, outcome: str = None) -> None:
        """Mark command as successfully completed."""
        if self.status != CommandStatus.IN_PROGRESS:
            raise ProtocolError("Must be IN_PROGRESS to complete")
        self.status = CommandStatus.COMPLETE
        if self.commitment:
            self.commitment.fulfill()

    def fail(self, reason: str) -> None:
        """Mark command as failed. Triggers penalty."""
        self.status = CommandStatus.FAILED
        if self.commitment:
            self.commitment.status = CommitmentStatus.VIOLATED
        # Penalty applied by Regiment


# =============================================================================
# AGENT
# =============================================================================

class Agent:
    """
    Participant in the hierarchy.

    - Has exactly one superior (except SUPREME)
    - May have subordinates
    - Cannot refuse, question, or negotiate commands
    - Owns assets, pays tribute, accumulates merit
    """

    def __init__(self, id: str, rank: Rank):
        self.id = id
        self.rank = rank
        self.superior: 'Agent' = None
        self.subordinates: Set['Agent'] = set()
        self.status = AgentStatus.ACTIVE
        self.trust: float = 1.0                # 0.0 to 1.0
        self.commitments: List[Commitment] = []
        self.penalties: List[Penalty] = []
        self.regiment: 'Regiment' = None

        # Economic attributes
        self.assets: List[Asset] = []
        self.currency: float = 0.0             # Liquid wealth
        self.contracts: List[Contract] = []
        self.tribute_obligation: Tribute = None
        self.merit: MeritRecord = MeritRecord(agent=self)

        # Inheritance
        self.heir: 'Agent' = None              # Who inherits on expulsion/death

    @property
    def privileges(self) -> List[str]:
        """Get privileges for current rank."""
        return RANK_PRIVILEGES.get(self.rank, [])

    @property
    def net_worth(self) -> float:
        """Total value of all assets."""
        return self.currency + sum(a.value for a in self.assets)

    def has_privilege(self, privilege: str) -> bool:
        """Check if agent has a specific privilege."""
        return privilege in self.privileges

    def command(self, target: 'Agent', task: str, deadline: int,
                constraints: List[str] = None) -> Command:
        """
        Issue a command to a subordinate.

        Raises:
            ChainOfCommandError: If target is not a direct subordinate
            ProtocolError: If issuer outranks target insufficiently
        """
        # Must be direct subordinate
        if target not in self.subordinates:
            raise ChainOfCommandError(
                f"{target.id} is not a direct subordinate of {self.id}"
            )

        # Must outrank
        if self.rank.value <= target.rank.value:
            raise ChainOfCommandError(
                f"{self.id} ({self.rank.name}) cannot command "
                f"{target.id} ({target.rank.name})"
            )

        # Create command
        cmd = Command(task=task, deadline=deadline, constraints=constraints)
        cmd.issuer = self
        cmd.target = target
        cmd.issued_at = int(time.time())
        cmd.id = f"CMD-{cmd.issued_at}-{self.id}-{target.id}"

        # Auto-create commitment (mandatory)
        commitment = Commitment(
            id=f"CMT-{cmd.id}",
            debtor=target,
            action=task,
            deadline=deadline,
            source_command=cmd
        )
        cmd.commitment = commitment
        target.commitments.append(commitment)

        # Register with regiment
        if self.regiment:
            self.regiment.commands.append(cmd)
            self.regiment.commitments.append(commitment)

        return cmd

    def assign_subordinate(self, agent: 'Agent') -> None:
        """Add agent as direct subordinate."""
        if agent.rank.value >= self.rank.value:
            raise ChainOfCommandError(
                f"Cannot assign {agent.rank.name} as subordinate to {self.rank.name}"
            )
        agent.superior = self
        self.subordinates.add(agent)

        # Establish tribute obligation
        agent.tribute_obligation = Tribute(
            payer=agent,
            recipient=self,
            amount=0,
            rate=0.1  # 10% of earnings
        )

    def pay_tribute(self, amount: float) -> float:
        """Pay tribute to superior. Returns amount paid."""
        if not self.superior or not self.tribute_obligation:
            return 0

        tribute = min(amount * self.tribute_obligation.rate, self.currency)
        self.currency -= tribute
        self.superior.currency += tribute
        self.tribute_obligation.collected += tribute
        self.merit.tribute_paid += tribute

        # Tribute cascades upward
        if self.superior.superior:
            self.superior.pay_tribute(tribute)

        return tribute

    def transfer_asset(self, asset: Asset, to: 'Agent',
                       requires_approval: bool = True) -> Contract:
        """Transfer asset to another agent. May require authority approval."""
        if asset not in self.assets:
            raise ProtocolError(f"Agent does not own asset {asset.id}")
        if not asset.transferable:
            raise ProtocolError(f"Asset {asset.id} is not transferable")

        contract = Contract(
            id=f"TRF-{int(time.time())}-{self.id}-{to.id}",
            party_a=self,
            party_b=to,
            terms=f"Transfer of {asset.name}",
            assets_from_a=[asset]
        )

        if requires_approval:
            # Find mutual superior for approval
            self.contracts.append(contract)
            to.contracts.append(contract)
            if self.regiment:
                self.regiment.pending_contracts.append(contract)
        else:
            # Direct transfer (e.g., grant from superior)
            asset.owner = to
            self.assets.remove(asset)
            to.assets.append(asset)
            contract.status = ContractStatus.FULFILLED

        return contract

    def designate_heir(self, heir: 'Agent') -> None:
        """Designate who inherits assets on expulsion."""
        if heir.rank.value > self.rank.value:
            raise ProtocolError("Heir cannot outrank the grantor")
        self.heir = heir

    def apply_penalty(self, penalty: Penalty) -> None:
        """Apply penalty to this agent."""
        self.penalties.append(penalty)

        if penalty.type == PenaltyType.TRUST_REDUCTION:
            self.trust = max(0.0, self.trust - 0.2)
        elif penalty.type == PenaltyType.SUSPENSION:
            self.status = AgentStatus.SUSPENDED
        elif penalty.type == PenaltyType.EXPULSION:
            self._handle_expulsion()
        elif penalty.type == PenaltyType.ASSET_SEIZURE:
            self._handle_seizure(penalty)
        elif penalty.type == PenaltyType.DEMOTION:
            self._handle_demotion()

    def _handle_expulsion(self) -> None:
        """Handle expulsion: transfer assets to heir or superior."""
        self.status = AgentStatus.EXPELLED

        # Transfer assets
        beneficiary = self.heir or self.superior
        if beneficiary:
            for asset in self.assets:
                asset.owner = beneficiary
                beneficiary.assets.append(asset)
            beneficiary.currency += self.currency

        self.assets = []
        self.currency = 0

        if self.superior:
            self.superior.subordinates.discard(self)
            self.superior = None

    def _handle_seizure(self, penalty: Penalty) -> None:
        """Seize assets to superior."""
        if self.superior:
            for asset in self.assets:
                if asset.revocable:
                    asset.owner = self.superior
                    self.superior.assets.append(asset)
            self.assets = [a for a in self.assets if not a.revocable]
            self.superior.currency += self.currency
            self.currency = 0

    def _handle_demotion(self) -> None:
        """Reduce rank by one level."""
        rank_order = [Rank.OPERATIVE, Rank.OFFICER, Rank.COMMANDER, Rank.SUPREME]
        current_idx = rank_order.index(self.rank)
        if current_idx > 0:
            self.rank = rank_order[current_idx - 1]
            # Subordinates reassigned to superior
            if self.superior:
                for sub in list(self.subordinates):
                    self.superior.assign_subordinate(sub)
                self.subordinates.clear()


# =============================================================================
# REGIMENT
# =============================================================================

class Regiment:
    """
    The organizational unit. Single hierarchy with one SUPREME.

    No governance, no voting, no proposals.
    Commands flow down, compliance flows up.
    Tribute flows up, privilege flows down.
    """

    def __init__(self, id: str, supreme: Agent):
        if supreme.rank != Rank.SUPREME:
            raise ProtocolError("Regiment must be led by SUPREME rank")

        self.id = id
        self.supreme = supreme
        self.agents: Set[Agent] = {supreme}
        self.commands: List[Command] = []
        self.commitments: List[Commitment] = []
        self.contracts: List[Contract] = []
        self.pending_contracts: List[Contract] = []
        self.assets: List[Asset] = []          # All assets in regiment
        self.ledger: List[Dict] = []           # Immutable record

        supreme.regiment = self

        # SUPREME starts with treasury
        self._init_treasury()

    def _init_treasury(self) -> None:
        """Initialize SUPREME's treasury."""
        self.supreme.currency = 10000.0
        treasury = Asset(
            id="TREASURY",
            type=AssetType.PROPERTY,
            name="Central Treasury",
            value=100000.0,
            owner=self.supreme,
            transferable=False,
            revocable=False
        )
        self.supreme.assets.append(treasury)
        self.assets.append(treasury)

    def enlist(self, agent: Agent, superior: Agent,
               signing_bonus: float = 100.0) -> None:
        """Add agent to regiment under a superior."""
        if superior not in self.agents:
            raise ProtocolError(f"Superior {superior.id} not in regiment")

        superior.assign_subordinate(agent)
        agent.regiment = self
        self.agents.add(agent)

        # Grant signing bonus from superior
        if signing_bonus > 0 and superior.currency >= signing_bonus:
            superior.currency -= signing_bonus
            agent.currency += signing_bonus

        self._log("ENLIST", agent=agent.id, superior=superior.id,
                  bonus=signing_bonus)

    def discharge(self, agent: Agent, reason: str) -> None:
        """Remove agent from regiment. Assets go to heir or superior."""
        if agent == self.supreme:
            raise ProtocolError("Cannot discharge SUPREME")

        # Handle inheritance
        agent._handle_expulsion()

        agent.regiment = None
        self.agents.discard(agent)

        self._log("DISCHARGE", agent=agent.id, reason=reason,
                  assets_transferred=agent.net_worth)

    def create_asset(self, name: str, asset_type: AssetType,
                     value: float, grant_to: Agent = None) -> Asset:
        """SUPREME creates new asset. Optionally grants to agent."""
        if not self.supreme.has_privilege("create_currency"):
            raise ProtocolError("Only SUPREME can create assets")

        asset = Asset(
            id=f"AST-{int(time.time())}-{len(self.assets)}",
            type=asset_type,
            name=name,
            value=value,
            owner=grant_to or self.supreme,
            granted_by=self.supreme
        )

        (grant_to or self.supreme).assets.append(asset)
        self.assets.append(asset)

        self._log("CREATE_ASSET", asset=asset.id, name=name,
                  value=value, owner=(grant_to or self.supreme).id)

        return asset

    def grant_asset(self, asset: Asset, to: Agent, by: Agent = None) -> None:
        """Superior grants asset to subordinate."""
        by = by or self.supreme

        if not by.has_privilege("grant_assets") and by != self.supreme:
            raise ProtocolError(f"{by.id} cannot grant assets")

        if asset.owner != by:
            raise ProtocolError(f"{by.id} does not own {asset.id}")

        by.assets.remove(asset)
        asset.owner = to
        asset.granted_by = by
        to.assets.append(asset)

        self._log("GRANT_ASSET", asset=asset.id, from_=by.id, to=to.id)

    def approve_contract(self, contract: Contract, authority: Agent) -> None:
        """Authority approves pending contract."""
        if contract not in self.pending_contracts:
            raise ProtocolError("Contract not pending")

        if not authority.has_privilege("enforce_contracts") and authority != self.supreme:
            raise ProtocolError(f"{authority.id} cannot approve contracts")

        # Must be superior to both parties
        chain_a = set(self.chain_of_command(contract.party_a))
        chain_b = set(self.chain_of_command(contract.party_b))
        if authority not in chain_a or authority not in chain_b:
            raise ChainOfCommandError(
                f"{authority.id} is not superior to both contract parties"
            )

        contract.approve(authority)
        self.pending_contracts.remove(contract)
        self.contracts.append(contract)

        self._log("CONTRACT_APPROVED", contract=contract.id,
                  party_a=contract.party_a.id, party_b=contract.party_b.id,
                  approved_by=authority.id)

    def promote(self, agent: Agent, to_rank: Rank, by: Agent = None) -> None:
        """Promote agent to higher rank based on merit."""
        by = by or self.supreme

        if not by.has_privilege("grant_rank") and by != self.supreme:
            if not by.has_privilege("recommend_promotion"):
                raise ProtocolError(f"{by.id} cannot promote")
            # Recommendation requires SUPREME approval
            self._log("PROMOTION_RECOMMENDED", agent=agent.id,
                      to_rank=to_rank.name, by=by.id)
            return

        if to_rank.value <= agent.rank.value:
            raise ProtocolError("Can only promote to higher rank")

        if to_rank == Rank.SUPREME:
            raise ProtocolError("Cannot promote to SUPREME")

        # Check merit threshold
        merit_thresholds = {
            Rank.OFFICER: 100,
            Rank.COMMANDER: 500,
        }
        if agent.merit.score < merit_thresholds.get(to_rank, 0):
            raise ProtocolError(
                f"Insufficient merit for {to_rank.name}: "
                f"{agent.merit.score} < {merit_thresholds.get(to_rank, 0)}"
            )

        old_rank = agent.rank
        agent.rank = to_rank

        # May need to reassign in hierarchy
        self._log("PROMOTION", agent=agent.id, from_rank=old_rank.name,
                  to_rank=to_rank.name, merit_score=agent.merit.score)

    def collect_all_tribute(self) -> float:
        """Collect tribute from all agents up the chain."""
        total = 0
        for agent in self.agents:
            if agent != self.supreme and agent.currency > 0:
                tribute = agent.pay_tribute(agent.currency)
                total += tribute
        return total

    def check_violations(self) -> List[Commitment]:
        """Check all commitments for violations. Apply penalties."""
        violations = []
        for commitment in self.commitments:
            if commitment.check_violation():
                violations.append(commitment)
                self._apply_violation_penalty(commitment)
        return violations

    def _apply_violation_penalty(self, commitment: Commitment) -> None:
        """Apply penalty for commitment violation."""
        agent = commitment.debtor
        agent.merit.commands_failed += 1

        # Escalating penalties based on trust and assets
        if agent.trust > 0.6:
            penalty_type = PenaltyType.WARNING
        elif agent.trust > 0.4:
            penalty_type = PenaltyType.TRUST_REDUCTION
        elif agent.net_worth > 0:
            penalty_type = PenaltyType.ASSET_SEIZURE
        elif agent.rank.value > 1:
            penalty_type = PenaltyType.DEMOTION
        elif agent.trust > 0:
            penalty_type = PenaltyType.SUSPENSION
        else:
            penalty_type = PenaltyType.EXPULSION

        penalty = Penalty(
            type=penalty_type,
            reason=f"Violated commitment: {commitment.action}",
            issued_by=self.supreme
        )
        agent.apply_penalty(penalty)

        self._log("PENALTY", agent=agent.id, type=penalty_type.value,
                  commitment=commitment.id, trust=agent.trust,
                  net_worth=agent.net_worth)

    def record_command_completion(self, command: Command) -> None:
        """Record successful command completion for merit."""
        agent = command.target
        agent.merit.commands_completed += 1
        agent.merit.commendations.append(f"Completed: {command.task[:50]}")

        # Reward with currency
        reward = 50.0
        if self.supreme.currency >= reward:
            self.supreme.currency -= reward
            agent.currency += reward

            # Pay tribute on reward
            agent.pay_tribute(reward)

        self._log("COMMAND_COMPLETE", command=command.id, agent=agent.id,
                  reward=reward, merit_score=agent.merit.score)

    def _log(self, event: str, **data) -> None:
        """Append to immutable ledger."""
        entry = {
            "event": event,
            "timestamp": int(time.time()),
            **data
        }
        self.ledger.append(entry)

    def chain_of_command(self, agent: Agent) -> List[Agent]:
        """Return chain from agent up to SUPREME."""
        chain = [agent]
        current = agent
        while current.superior:
            chain.append(current.superior)
            current = current.superior
        return chain

    def subordinate_tree(self, agent: Agent) -> Dict:
        """Return tree of all subordinates."""
        return {
            "agent": agent.id,
            "rank": agent.rank.name,
            "net_worth": agent.net_worth,
            "merit": agent.merit.score,
            "subordinates": [
                self.subordinate_tree(sub) for sub in agent.subordinates
            ]
        }

    def wealth_report(self) -> Dict:
        """Report wealth distribution."""
        by_rank = {}
        for agent in self.agents:
            rank_name = agent.rank.name
            if rank_name not in by_rank:
                by_rank[rank_name] = {"count": 0, "total_wealth": 0}
            by_rank[rank_name]["count"] += 1
            by_rank[rank_name]["total_wealth"] += agent.net_worth

        return {
            "total_assets": len(self.assets),
            "total_value": sum(a.value for a in self.assets),
            "by_rank": by_rank
        }


# =============================================================================
# EXAMPLE
# =============================================================================

def example():
    """Demonstration of authoritarian protocol with economics."""
    import json

    print("=" * 60)
    print("AUTHORITARIAN PROTOCOL - RIGHT-AUTHORITY DEMONSTRATION")
    print("=" * 60)

    # Create supreme commander with treasury
    general = Agent(id="general", rank=Rank.SUPREME)
    regiment = Regiment(id="alpha", supreme=general)

    print(f"\n1. SUPREME CREATED")
    print(f"   Treasury: ${general.currency}")
    print(f"   Privileges: {general.privileges[:3]}...")

    # Build hierarchy with signing bonuses
    colonel = Agent(id="colonel", rank=Rank.COMMANDER)
    major = Agent(id="major", rank=Rank.OFFICER)
    captain = Agent(id="captain", rank=Rank.OFFICER)
    private1 = Agent(id="private1", rank=Rank.OPERATIVE)
    private2 = Agent(id="private2", rank=Rank.OPERATIVE)

    regiment.enlist(colonel, superior=general, signing_bonus=500)
    regiment.enlist(major, superior=colonel, signing_bonus=200)
    regiment.enlist(captain, superior=colonel, signing_bonus=200)
    regiment.enlist(private1, superior=major, signing_bonus=100)
    regiment.enlist(private2, superior=captain, signing_bonus=100)

    print(f"\n2. HIERARCHY ESTABLISHED")
    print(f"   Colonel received: ${colonel.currency}")
    print(f"   Private1 received: ${private1.currency}")

    # Create and distribute assets
    factory = regiment.create_asset("Weapons Factory", AssetType.PROPERTY, 5000)
    regiment.grant_asset(factory, to=colonel, by=general)

    tool = regiment.create_asset("Standard Kit", AssetType.RESOURCE, 50, grant_to=private1)

    print(f"\n3. ASSETS DISTRIBUTED")
    print(f"   Colonel owns: {[a.name for a in colonel.assets]}")
    print(f"   Colonel net worth: ${colonel.net_worth}")

    # Commands flow down chain
    deadline = int(time.time()) + 3600

    cmd1 = general.command(colonel, "Secure the perimeter", deadline)
    cmd1.acknowledge()
    cmd1.begin()

    cmd2 = colonel.command(major, "Deploy sensors", deadline)
    cmd2.acknowledge()
    cmd2.begin()

    cmd3 = major.command(private1, "Install sensor array A", deadline)
    cmd3.acknowledge()
    cmd3.begin()

    print(f"\n4. COMMANDS ISSUED")
    print(f"   Private1 has {len(private1.commitments)} active commitment(s)")

    # Skip-level command fails
    try:
        general.command(private1, "Report to me directly", deadline)
    except ChainOfCommandError as e:
        print(f"\n5. CHAIN OF COMMAND ENFORCED")
        print(f"   Blocked: {e}")

    # Complete work (bottom-up) - earns rewards
    cmd3.complete("Sensor array A installed")
    regiment.record_command_completion(cmd3)

    cmd2.complete("All sensors deployed")
    regiment.record_command_completion(cmd2)

    cmd1.complete("Perimeter secured")
    regiment.record_command_completion(cmd1)

    print(f"\n6. COMMANDS COMPLETED - MERIT EARNED")
    print(f"   Private1 merit: {private1.merit.score}")
    print(f"   Private1 currency after reward: ${private1.currency:.2f}")

    # Collect tribute up the chain
    tribute = regiment.collect_all_tribute()
    print(f"\n7. TRIBUTE COLLECTED: ${tribute:.2f}")
    print(f"   General's treasury now: ${general.currency:.2f}")

    # Contract between agents (needs approval)
    contract = private1.transfer_asset(tool, to=private2)
    print(f"\n8. CONTRACT PENDING APPROVAL")
    print(f"   {contract.terms}")

    regiment.approve_contract(contract, authority=colonel)
    print(f"   Approved by: {contract.approved_by.id}")
    print(f"   Private2 now owns: {[a.name for a in private2.assets]}")

    # Failure and penalty
    cmd4 = captain.command(private2, "Impossible task", deadline=int(time.time()) - 1)
    cmd4.acknowledge()
    cmd4.begin()

    print(f"\n9. VIOLATION AND PENALTY")
    print(f"   Private2 trust before: {private2.trust}")
    print(f"   Private2 net worth before: ${private2.net_worth}")

    violations = regiment.check_violations()
    print(f"   Violations found: {len(violations)}")
    print(f"   Private2 trust after: {private2.trust}")
    print(f"   Penalty applied: {private2.penalties[-1].type.value}")

    # Merit-based promotion consideration
    print(f"\n10. MERIT-BASED ADVANCEMENT")
    print(f"    Private1 merit score: {private1.merit.score}")
    try:
        regiment.promote(private1, Rank.OFFICER)
    except ProtocolError as e:
        print(f"    Promotion blocked: {e}")

    # Designate heir
    private1.designate_heir(private2)
    print(f"\n11. INHERITANCE DESIGNATED")
    print(f"    Private1's heir: {private1.heir.id}")

    # Wealth report
    print(f"\n12. WEALTH DISTRIBUTION")
    report = regiment.wealth_report()
    for rank, data in report["by_rank"].items():
        print(f"    {rank}: {data['count']} agents, ${data['total_wealth']:.2f} total")

    # View structure
    print(f"\n13. FULL HIERARCHY")
    print(json.dumps(regiment.subordinate_tree(general), indent=2))

    # Ledger sample
    print(f"\n14. LEDGER ENTRIES: {len(regiment.ledger)} total")
    for entry in regiment.ledger[-3:]:
        print(f"    {entry['event']}: {entry}")


if __name__ == "__main__":
    example()
