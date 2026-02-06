"""
Libertarian-Left Protocol
=========================

Voluntary coordination without hierarchy or private property.
Mutual aid, collective resources, consensus, autonomy.

Political Compass Position: Bottom-Left
- Vertical: Libertarian — no hierarchy, no coercion, voluntary association
- Horizontal: Left — collective ownership, gift economy, mutual aid

Version: LIB-LEFT/1.0
"""

from typing import Optional, List, Dict, Set, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import time


# =============================================================================
# NO EXCEPTIONS FOR AUTHORITY - Only coordination issues
# =============================================================================

class CoordinationIssue(Exception):
    """Not an error - just needs attention."""
    pass


class ConsentWithdrawn(CoordinationIssue):
    """Someone withdrew consent - need to adapt."""
    pass


class NeedsDiscussion(CoordinationIssue):
    """No consensus yet - needs more dialogue."""
    pass


# =============================================================================
# ENUMS (Minimal - avoid categories that create hierarchy)
# =============================================================================

class Availability(Enum):
    """Self-declared availability, not imposed role."""
    AVAILABLE = "available"
    BUSY = "busy"
    AWAY = "away"
    FOCUSING = "focusing"


class IntentionStatus(Enum):
    """Status of a voluntary intention (not commitment)."""
    STATED = "stated"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CHANGED = "changed"          # Changed mind - totally fine
    WITHDRAWN = "withdrawn"      # No longer intending - also fine


class ProposalState(Enum):
    """Consensus-seeking proposal state."""
    DISCUSSING = "discussing"
    SEEKING_CONSENSUS = "seeking_consensus"
    CONSENSUS_REACHED = "consensus_reached"
    NO_CONSENSUS = "no_consensus"
    WITHDRAWN = "withdrawn"


class NeedUrgency(Enum):
    """Self-assessed urgency of a need."""
    WHENEVER = "whenever"        # No rush
    SOON = "soon"                # Would be nice soon
    PRESSING = "pressing"        # Genuinely needed
    URGENT = "urgent"            # Time-sensitive


# =============================================================================
# MUTUAL AID
# =============================================================================

@dataclass
class Need:
    """
    Expression of need - not a demand, just information.
    Others may freely choose to help or not.
    """
    id: str
    requester: 'Being'
    description: str
    urgency: NeedUrgency = NeedUrgency.WHENEVER
    context: str = ""            # Why needed, for understanding
    offers: List['Offer'] = field(default_factory=list)
    met: bool = False
    met_by: List['Being'] = field(default_factory=list)
    created_at: int = field(default_factory=lambda: int(time.time()))

    def mark_met(self, by: List['Being']) -> None:
        self.met = True
        self.met_by = by


@dataclass
class Offer:
    """
    Voluntary offer to help - can be withdrawn anytime.
    No obligation is created.
    """
    id: str
    offerer: 'Being'
    description: str
    for_need: Need = None        # Optional - can be general offer
    available_until: int = None  # Optional time limit
    withdrawn: bool = False
    created_at: int = field(default_factory=lambda: int(time.time()))

    def withdraw(self) -> None:
        """Can always withdraw - no explanation needed."""
        self.withdrawn = True


@dataclass
class Gift:
    """
    Freely given resource - no strings attached.
    No reciprocity expected or tracked.
    """
    id: str
    giver: 'Being'
    receiver: 'Being'
    description: str
    value_estimate: float = None  # Optional, just for information
    created_at: int = field(default_factory=lambda: int(time.time()))


# =============================================================================
# COLLECTIVE RESOURCES
# =============================================================================

@dataclass
class SharedResource:
    """
    Resource belonging to the collective, not individuals.
    Access based on need, not ownership.
    """
    id: str
    name: str
    description: str
    quantity: float = 1.0
    replenishable: bool = True
    currently_with: 'Being' = None   # Who's using it now (temporary)
    notes: List[str] = field(default_factory=list)

    def use(self, by: 'Being', note: str = None) -> None:
        """Someone is using it - not ownership, just coordination."""
        self.currently_with = by
        if note:
            self.notes.append(f"{by.name}: {note}")

    def release(self) -> None:
        """Done using - available for others."""
        self.currently_with = None


@dataclass
class CommonStore:
    """
    Collective pool of resources - take what you need, give what you can.
    No tracking of "fair share" - abundance mindset.
    """
    resources: Dict[str, SharedResource] = field(default_factory=dict)
    currency_equivalent: float = 0.0  # If interfacing with outside economy

    def add(self, resource: SharedResource) -> None:
        self.resources[resource.id] = resource

    def contribute(self, amount: float, description: str = "") -> None:
        """Contribute to common - no tracking who gave what."""
        self.currency_equivalent += amount

    def take_what_needed(self, amount: float, reason: str = "") -> float:
        """Take what you need - trust-based."""
        taken = min(amount, self.currency_equivalent)
        self.currency_equivalent -= taken
        return taken


# =============================================================================
# VOLUNTARY COORDINATION
# =============================================================================

@dataclass
class Intention:
    """
    Voluntary statement of what someone plans to do.
    NOT a commitment - can change anytime without penalty.
    Just helps others coordinate.
    """
    id: str
    being: 'Being'
    description: str
    status: IntentionStatus = IntentionStatus.STATED
    context: str = ""
    complements: List['Intention'] = field(default_factory=list)  # Related intentions
    created_at: int = field(default_factory=lambda: int(time.time()))

    def update(self, new_description: str) -> None:
        """Change intention - always allowed."""
        self.description = new_description
        self.status = IntentionStatus.CHANGED

    def withdraw(self) -> None:
        """Withdraw intention - no penalty, no judgment."""
        self.status = IntentionStatus.WITHDRAWN

    def complete(self) -> None:
        self.status = IntentionStatus.COMPLETED


@dataclass
class Proposal:
    """
    Proposal seeking consensus - not votes, but consent.
    Passes only when no one has unresolved concerns.
    """
    id: str
    proposer: 'Being'
    description: str
    rationale: str
    state: ProposalState = ProposalState.DISCUSSING
    consents: Set[str] = field(default_factory=set)      # Being IDs who consent
    concerns: Dict[str, str] = field(default_factory=dict)  # Being ID -> concern
    blocks: Dict[str, str] = field(default_factory=dict)    # Being ID -> block reason
    amendments: List[str] = field(default_factory=list)
    created_at: int = field(default_factory=lambda: int(time.time()))

    def consent(self, being: 'Being') -> None:
        """Express consent - not enthusiasm, just "I can live with this"."""
        self.consents.add(being.id)
        self.concerns.pop(being.id, None)
        self.blocks.pop(being.id, None)

    def raise_concern(self, being: 'Being', concern: str) -> None:
        """Raise concern - needs to be addressed, but doesn't block."""
        self.concerns[being.id] = concern

    def block(self, being: 'Being', reason: str) -> None:
        """Block - fundamental objection. Must be addressed or proposal fails."""
        self.blocks[being.id] = reason

    def amend(self, amendment: str) -> None:
        """Amend to address concerns."""
        self.amendments.append(amendment)
        # Clear concerns/blocks so people can reconsider
        self.state = ProposalState.DISCUSSING

    def check_consensus(self, all_beings: Set['Being']) -> ProposalState:
        """Check if consensus is reached."""
        if self.blocks:
            self.state = ProposalState.NO_CONSENSUS
        elif len(self.consents) == len(all_beings) and not self.concerns:
            self.state = ProposalState.CONSENSUS_REACHED
        else:
            self.state = ProposalState.SEEKING_CONSENSUS
        return self.state

    def withdraw(self) -> None:
        """Proposer can always withdraw."""
        self.state = ProposalState.WITHDRAWN


@dataclass
class Request:
    """
    Request for someone to do something - NOT a command.
    Recipient is completely free to decline.
    """
    id: str
    requester: 'Being'
    requested: 'Being'
    description: str
    context: str = ""
    response: str = None         # "yes", "no", "maybe", "later", etc.
    created_at: int = field(default_factory=lambda: int(time.time()))

    def respond(self, response: str) -> None:
        """Any response is valid - including "no"."""
        self.response = response


@dataclass
class Appreciation:
    """
    Expression of gratitude - the only "currency" that matters.
    Not tracked, not obligating, just genuine thanks.
    """
    giver: 'Being'
    receiver: 'Being'
    reason: str
    created_at: int = field(default_factory=lambda: int(time.time()))


# =============================================================================
# BEING (Not "Agent" - avoiding hierarchical language)
# =============================================================================

class Being:
    """
    Autonomous participant - no rank, no role, no status.
    Just a being with needs, abilities, and autonomy.
    """

    def __init__(self, name: str, abilities: List[str] = None):
        self.id = f"being-{name}-{int(time.time())}"
        self.name = name
        self.abilities = abilities or []
        self.availability = Availability.AVAILABLE

        # Relationships (voluntary, not hierarchical)
        self.collectives: Set['Collective'] = set()
        self.affinities: Set['Being'] = set()  # Beings I enjoy working with

        # Activity (not "property" or "obligations")
        self.intentions: List[Intention] = []
        self.needs_expressed: List[Need] = []
        self.offers_made: List[Offer] = []
        self.gifts_given: List[Gift] = []
        self.gifts_received: List[Gift] = []
        self.appreciations_given: List[Appreciation] = []
        self.appreciations_received: List[Appreciation] = []

    def express_need(self, description: str, urgency: NeedUrgency = NeedUrgency.WHENEVER,
                     context: str = "") -> Need:
        """Express a need - others may freely choose to help."""
        need = Need(
            id=f"need-{int(time.time())}-{self.id}",
            requester=self,
            description=description,
            urgency=urgency,
            context=context
        )
        self.needs_expressed.append(need)
        for collective in self.collectives:
            collective.needs.append(need)
        return need

    def offer_help(self, description: str, for_need: Need = None) -> Offer:
        """Offer help - can be general or for specific need."""
        offer = Offer(
            id=f"offer-{int(time.time())}-{self.id}",
            offerer=self,
            description=description,
            for_need=for_need
        )
        self.offers_made.append(offer)
        if for_need:
            for_need.offers.append(offer)
        for collective in self.collectives:
            collective.offers.append(offer)
        return offer

    def give(self, to: 'Being', description: str, value_estimate: float = None) -> Gift:
        """Give freely - no expectation of return."""
        gift = Gift(
            id=f"gift-{int(time.time())}-{self.id}",
            giver=self,
            receiver=to,
            description=description,
            value_estimate=value_estimate
        )
        self.gifts_given.append(gift)
        to.gifts_received.append(gift)
        return gift

    def appreciate(self, being: 'Being', reason: str) -> Appreciation:
        """Express appreciation - the social glue."""
        appreciation = Appreciation(
            giver=self,
            receiver=being,
            reason=reason
        )
        self.appreciations_given.append(appreciation)
        being.appreciations_received.append(appreciation)
        return appreciation

    def state_intention(self, description: str, context: str = "") -> Intention:
        """State what you plan to do - purely voluntary."""
        intention = Intention(
            id=f"intent-{int(time.time())}-{self.id}",
            being=self,
            description=description,
            context=context
        )
        self.intentions.append(intention)
        for collective in self.collectives:
            collective.intentions.append(intention)
        return intention

    def propose(self, description: str, rationale: str) -> Proposal:
        """Propose something to the collective(s)."""
        proposal = Proposal(
            id=f"prop-{int(time.time())}-{self.id}",
            proposer=self,
            description=description,
            rationale=rationale
        )
        for collective in self.collectives:
            collective.proposals.append(proposal)
        return proposal

    def request(self, of: 'Being', description: str, context: str = "") -> Request:
        """Request (not demand) something of another being."""
        return Request(
            id=f"req-{int(time.time())}-{self.id}",
            requester=self,
            requested=of,
            description=description,
            context=context
        )

    def set_availability(self, availability: Availability) -> None:
        """Update your own availability - self-determined."""
        self.availability = availability

    def form_affinity(self, with_being: 'Being') -> None:
        """Note affinity with another being - mutual preferred."""
        self.affinities.add(with_being)

    def consent(self, proposal: Proposal) -> None:
        """Express consent to a proposal."""
        proposal.consent(self)

    def raise_concern(self, proposal: Proposal, concern: str) -> None:
        """Raise a concern about a proposal."""
        proposal.raise_concern(self, concern)

    def block(self, proposal: Proposal, reason: str) -> None:
        """Block a proposal - fundamental objection."""
        proposal.block(self, reason)

    def join_collective(self, collective: 'Collective') -> None:
        """Freely join a collective."""
        self.collectives.add(collective)
        collective.beings.add(self)

    def leave_collective(self, collective: 'Collective') -> None:
        """Freely leave - no penalty, no drama."""
        self.collectives.discard(collective)
        collective.beings.discard(self)


# =============================================================================
# COLLECTIVE (Not "Organization" - avoiding hierarchical language)
# =============================================================================

class Collective:
    """
    Voluntary association of beings - no leaders, no structure.
    Exists only because people want to coordinate.
    Can dissolve anytime.
    """

    def __init__(self, name: str, purpose: str = ""):
        self.id = f"collective-{name}-{int(time.time())}"
        self.name = name
        self.purpose = purpose
        self.beings: Set[Being] = set()

        # Shared resources
        self.common_store = CommonStore()
        self.shared_resources: List[SharedResource] = []

        # Activity
        self.needs: List[Need] = []
        self.offers: List[Offer] = []
        self.intentions: List[Intention] = []
        self.proposals: List[Proposal] = []
        self.gifts: List[Gift] = []
        self.appreciations: List[Appreciation] = []

        # Memory (not "ledger" - just shared memory)
        self.memory: List[Dict] = []

    def add_shared_resource(self, name: str, description: str,
                            quantity: float = 1.0) -> SharedResource:
        """Add a resource to the commons."""
        resource = SharedResource(
            id=f"res-{int(time.time())}",
            name=name,
            description=description,
            quantity=quantity
        )
        self.shared_resources.append(resource)
        self.common_store.add(resource)
        self._remember("RESOURCE_ADDED", name=name, description=description)
        return resource

    def find_help_for(self, need: Need) -> List[Being]:
        """Find beings who might help with a need - no obligation."""
        potential_helpers = []
        for being in self.beings:
            if being.id == need.requester.id:
                continue
            if being.availability == Availability.AVAILABLE:
                # Check if any abilities match (loose matching)
                potential_helpers.append(being)
        return potential_helpers

    def match_offers_to_needs(self) -> List[tuple]:
        """Suggest matches between offers and needs - just information."""
        matches = []
        open_needs = [n for n in self.needs if not n.met]
        active_offers = [o for o in self.offers if not o.withdrawn]

        for need in open_needs:
            for offer in active_offers:
                # Simple matching - in reality would be more sophisticated
                matches.append((need, offer))

        return matches

    def check_proposal_consensus(self, proposal: Proposal) -> ProposalState:
        """Check if a proposal has consensus."""
        return proposal.check_consensus(self.beings)

    def unmet_needs(self) -> List[Need]:
        """List needs that haven't been met yet."""
        return [n for n in self.needs if not n.met]

    def available_beings(self) -> List[Being]:
        """List beings currently available."""
        return [b for b in self.beings if b.availability == Availability.AVAILABLE]

    def active_intentions(self) -> List[Intention]:
        """List intentions currently in progress."""
        return [i for i in self.intentions
                if i.status in [IntentionStatus.STATED, IntentionStatus.IN_PROGRESS]]

    def health_check(self) -> Dict:
        """Non-judgmental check on collective wellbeing."""
        return {
            "beings": len(self.beings),
            "available": len(self.available_beings()),
            "unmet_needs": len(self.unmet_needs()),
            "active_offers": len([o for o in self.offers if not o.withdrawn]),
            "active_intentions": len(self.active_intentions()),
            "pending_proposals": len([p for p in self.proposals
                                      if p.state == ProposalState.DISCUSSING]),
            "common_store_value": self.common_store.currency_equivalent,
            "shared_resources": len(self.shared_resources),
            "recent_gifts": len([g for g in self.gifts
                                 if g.created_at > time.time() - 86400]),
            "recent_appreciations": len([a for a in self.appreciations
                                         if a.created_at > time.time() - 86400]),
        }

    def dissolve(self) -> None:
        """
        Collective can dissolve - beings remain, resources discussed.
        No drama, just acknowledge it served its purpose.
        """
        for being in list(self.beings):
            being.leave_collective(self)
        self._remember("COLLECTIVE_DISSOLVED", reason="served its purpose")

    def _remember(self, event: str, **data) -> None:
        """Add to collective memory - not surveillance, just shared history."""
        self.memory.append({
            "event": event,
            "when": int(time.time()),
            **data
        })


# =============================================================================
# EXAMPLE
# =============================================================================

def example():
    """Demonstration of libertarian-left protocol."""
    import json

    print("=" * 60)
    print("LIBERTARIAN-LEFT PROTOCOL - MUTUAL AID DEMONSTRATION")
    print("=" * 60)

    # Create a collective (voluntary association)
    coop = Collective(
        name="Mutual Aid Network",
        purpose="Supporting each other freely"
    )

    print(f"\n1. COLLECTIVE FORMED")
    print(f"   Name: {coop.name}")
    print(f"   Purpose: {coop.purpose}")

    # Beings join freely (not "enlisted" or "assigned")
    river = Being(name="River", abilities=["gardening", "cooking"])
    sky = Being(name="Sky", abilities=["building", "repair"])
    sage = Being(name="Sage", abilities=["teaching", "writing"])
    moss = Being(name="Moss", abilities=["healing", "listening"])
    fern = Being(name="Fern", abilities=["organizing", "connecting"])

    for being in [river, sky, sage, moss, fern]:
        being.join_collective(coop)

    print(f"\n2. BEINGS JOINED FREELY")
    print(f"   {len(coop.beings)} beings in collective")
    print(f"   (No hierarchy, no roles, no ranks)")

    # Add shared resources to commons
    coop.add_shared_resource("Garden", "Community growing space", quantity=1)
    coop.add_shared_resource("Tool Library", "Shared tools for all", quantity=50)
    coop.add_shared_resource("Meeting Space", "Place to gather", quantity=1)
    coop.common_store.contribute(1000, "Initial collective fund")

    print(f"\n3. COMMONS ESTABLISHED")
    print(f"   Shared resources: {len(coop.shared_resources)}")
    print(f"   Common fund: ${coop.common_store.currency_equivalent}")
    print(f"   (Take what you need, give what you can)")

    # Someone expresses a need (not a demand)
    need = moss.express_need(
        description="Need help moving to new home this weekend",
        urgency=NeedUrgency.SOON,
        context="Found a place closer to the garden"
    )

    print(f"\n4. NEED EXPRESSED")
    print(f"   By: {need.requester.name}")
    print(f"   Need: {need.description}")
    print(f"   Urgency: {need.urgency.value}")

    # Others freely offer help
    offer1 = sky.offer_help("Can bring truck and help carry things", for_need=need)
    offer2 = river.offer_help("Can help pack and bring food for everyone", for_need=need)

    print(f"\n5. HELP OFFERED (voluntarily)")
    print(f"   {offer1.offerer.name}: {offer1.description}")
    print(f"   {offer2.offerer.name}: {offer2.description}")

    # Need is met through mutual aid
    need.mark_met(by=[sky, river])

    print(f"\n6. NEED MET THROUGH MUTUAL AID")
    print(f"   Helped by: {[b.name for b in need.met_by]}")

    # Appreciation expressed (the only "currency")
    moss.appreciate(sky, "Your help with the truck made everything possible")
    moss.appreciate(river, "The food and company meant so much")

    print(f"\n7. APPRECIATION EXPRESSED")
    print(f"   (Gratitude is the only tracking we do)")

    # Someone states an intention (not a commitment)
    intention = sage.state_intention(
        description="Planning to start a reading group",
        context="Thinking Tuesdays at the meeting space"
    )

    print(f"\n8. INTENTION STATED")
    print(f"   By: {sage.name}")
    print(f"   Intention: {intention.description}")
    print(f"   (Can change mind anytime - no penalty)")

    # Someone proposes something to the collective
    proposal = fern.propose(
        description="Create a skill-share calendar so we can learn from each other",
        rationale="Many of us have skills others want to learn"
    )

    print(f"\n9. PROPOSAL MADE")
    print(f"   By: {fern.name}")
    print(f"   Proposal: {proposal.description}")

    # Consensus process (not voting)
    river.consent(proposal)
    sky.consent(proposal)
    sage.raise_concern(proposal, "How do we handle scheduling conflicts?")
    moss.consent(proposal)

    print(f"\n10. CONSENSUS PROCESS")
    print(f"    Consents: {len(proposal.consents)}")
    print(f"    Concerns: {list(proposal.concerns.values())}")
    print(f"    Blocks: {len(proposal.blocks)}")

    # Address concern with amendment
    proposal.amend("Add: anyone can facilitate, we'll figure out conflicts together")
    sage.consent(proposal)  # Concern addressed

    fern.consent(proposal)  # Proposer also consents

    state = coop.check_proposal_consensus(proposal)
    print(f"\n11. CONSENSUS REACHED: {state.value}")
    print(f"    (All concerns addressed, no blocks)")

    # Someone makes a request (not a command)
    request = river.request(
        of=sage,
        description="Could you teach me about seed saving?",
        context="Want to preserve garden seeds for next year"
    )

    print(f"\n12. REQUEST MADE (not demand)")
    print(f"    From: {request.requester.name}")
    print(f"    To: {request.requested.name}")
    print(f"    Request: {request.description}")

    # Sage can freely respond
    request.respond("Yes! How about next week in the garden?")
    print(f"    Response: {request.response}")

    # Someone changes their intention (totally fine)
    intention.update("Reading group will be biweekly instead")
    print(f"\n13. INTENTION CHANGED")
    print(f"    {sage.name} updated: {intention.description}")
    print(f"    (No penalty, no judgment)")

    # Gift freely given
    gift = sky.give(
        to=moss,
        description="Built you a bookshelf for the new place",
        value_estimate=100
    )

    print(f"\n14. GIFT GIVEN")
    print(f"    From: {gift.giver.name}")
    print(f"    To: {gift.receiver.name}")
    print(f"    Gift: {gift.description}")
    print(f"    (No strings attached)")

    # Someone can leave freely
    print(f"\n15. FREEDOM TO LEAVE")
    print(f"    Anyone can leave anytime - no penalty, no drama")
    print(f"    Current beings: {len(coop.beings)}")

    # Collective health check
    health = coop.health_check()
    print(f"\n16. COLLECTIVE WELLBEING")
    print(json.dumps(health, indent=2))

    # Affinity noted
    river.form_affinity(sage)
    sage.form_affinity(river)
    print(f"\n17. AFFINITIES FORM NATURALLY")
    print(f"    (People who enjoy working together find each other)")

    print(f"\n18. MEMORY: {len(coop.memory)} moments remembered")
    print(f"    (Not surveillance - just shared history)")

    print("\n" + "=" * 60)
    print("KEY PRINCIPLES DEMONSTRATED:")
    print("=" * 60)
    print("""
    • No hierarchy — no leaders, no ranks, no commands
    • Voluntary — join/leave freely, offers can be withdrawn
    • Mutual aid — help based on need, not exchange
    • Consensus — decisions require everyone's consent
    • Gift economy — give freely, no tracking of "fair share"
    • Autonomy — each being decides for themselves
    • Appreciation — gratitude is the only "currency"
    • No penalties — changing your mind is always okay
    """)


if __name__ == "__main__":
    example()
