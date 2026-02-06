"""
Authoritarian Protocol
======================

Strict top-down command-and-control coordination.
No proposals, no feedback, no negotiation.

Version: AP/1.0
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

    def apply_penalty(self, penalty: Penalty) -> None:
        """Apply penalty to this agent."""
        self.penalties.append(penalty)

        if penalty.type == PenaltyType.TRUST_REDUCTION:
            self.trust = max(0.0, self.trust - 0.2)
        elif penalty.type == PenaltyType.SUSPENSION:
            self.status = AgentStatus.SUSPENDED
        elif penalty.type == PenaltyType.EXPULSION:
            self.status = AgentStatus.EXPELLED
            if self.superior:
                self.superior.subordinates.discard(self)
                self.superior = None


# =============================================================================
# REGIMENT
# =============================================================================

class Regiment:
    """
    The organizational unit. Single hierarchy with one SUPREME.

    No governance, no voting, no proposals.
    Commands flow down, compliance flows up.
    """

    def __init__(self, id: str, supreme: Agent):
        if supreme.rank != Rank.SUPREME:
            raise ProtocolError("Regiment must be led by SUPREME rank")

        self.id = id
        self.supreme = supreme
        self.agents: Set[Agent] = {supreme}
        self.commands: List[Command] = []
        self.commitments: List[Commitment] = []
        self.ledger: List[Dict] = []           # Immutable record

        supreme.regiment = self

    def enlist(self, agent: Agent, superior: Agent) -> None:
        """Add agent to regiment under a superior."""
        if superior not in self.agents:
            raise ProtocolError(f"Superior {superior.id} not in regiment")

        superior.assign_subordinate(agent)
        agent.regiment = self
        self.agents.add(agent)

        self._log("ENLIST", agent=agent.id, superior=superior.id)

    def discharge(self, agent: Agent, reason: str) -> None:
        """Remove agent from regiment."""
        if agent == self.supreme:
            raise ProtocolError("Cannot discharge SUPREME")

        # Reassign subordinates to agent's superior
        for sub in list(agent.subordinates):
            if agent.superior:
                agent.superior.assign_subordinate(sub)
            agent.subordinates.discard(sub)

        if agent.superior:
            agent.superior.subordinates.discard(agent)

        agent.status = AgentStatus.EXPELLED
        agent.regiment = None
        self.agents.discard(agent)

        self._log("DISCHARGE", agent=agent.id, reason=reason)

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

        # Escalating penalties based on trust
        if agent.trust > 0.6:
            penalty_type = PenaltyType.WARNING
        elif agent.trust > 0.3:
            penalty_type = PenaltyType.TRUST_REDUCTION
        elif agent.trust > 0.0:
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
                  commitment=commitment.id)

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
            "subordinates": [
                self.subordinate_tree(sub) for sub in agent.subordinates
            ]
        }


# =============================================================================
# EXAMPLE
# =============================================================================

def example():
    """Demonstration of authoritarian protocol."""

    # Create supreme commander
    general = Agent(id="general", rank=Rank.SUPREME)
    regiment = Regiment(id="alpha", supreme=general)

    # Build hierarchy
    colonel = Agent(id="colonel", rank=Rank.COMMANDER)
    major = Agent(id="major", rank=Rank.OFFICER)
    captain = Agent(id="captain", rank=Rank.OFFICER)
    private1 = Agent(id="private1", rank=Rank.OPERATIVE)
    private2 = Agent(id="private2", rank=Rank.OPERATIVE)

    regiment.enlist(colonel, superior=general)
    regiment.enlist(major, superior=colonel)
    regiment.enlist(captain, superior=colonel)
    regiment.enlist(private1, superior=major)
    regiment.enlist(private2, superior=captain)

    # Commands flow down chain
    deadline = int(time.time()) + 3600  # 1 hour

    cmd1 = general.command(colonel, "Secure the perimeter", deadline)
    cmd1.acknowledge()
    cmd1.begin()

    cmd2 = colonel.command(major, "Deploy sensors", deadline)
    cmd2.acknowledge()
    cmd2.begin()

    cmd3 = major.command(private1, "Install sensor array A", deadline)
    cmd3.acknowledge()
    cmd3.begin()

    # Skip-level command fails
    try:
        general.command(private1, "Report to me directly", deadline)
    except ChainOfCommandError as e:
        print(f"Chain of command enforced: {e}")

    # Complete work (bottom-up)
    cmd3.complete("Sensor array A installed")
    cmd2.complete("All sensors deployed")
    cmd1.complete("Perimeter secured")

    # Failure example
    cmd4 = captain.command(private2, "Impossible task", deadline=int(time.time()) - 1)
    cmd4.acknowledge()
    cmd4.begin()

    # Check for violations
    violations = regiment.check_violations()
    print(f"Violations found: {len(violations)}")
    print(f"Private2 trust after violation: {private2.trust}")
    print(f"Private2 status: {private2.status.value}")

    # View structure
    print("\nChain of command for private1:")
    for agent in regiment.chain_of_command(private1):
        print(f"  {agent.rank.name}: {agent.id}")

    print("\nFull hierarchy:")
    import json
    print(json.dumps(regiment.subordinate_tree(general), indent=2))


if __name__ == "__main__":
    example()
