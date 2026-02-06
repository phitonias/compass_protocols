"""
Libertarian-Right Protocol
==========================

Voluntary coordination through contracts and markets.
No state, no collective — only individuals and agreements.

Political Compass Position: Bottom-Right
- Vertical: Libertarian — no state, no coercion, self-sovereignty
- Horizontal: Right — absolute private property, free markets, contracts

Also known as: Anarcho-Capitalism, Voluntaryism, Market Anarchy

Version: LIB-RIGHT/1.0
"""

from typing import Optional, List, Dict, Set, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import time
import hashlib


# =============================================================================
# EXCEPTIONS
# =============================================================================

class ContractBreach(Exception):
    """Contract terms violated - triggers enforcement clause."""
    pass


class PropertyViolation(Exception):
    """Someone's property rights violated."""
    pass


class InsufficientFunds(Exception):
    """Can't afford the transaction."""
    pass


# =============================================================================
# ENUMS
# =============================================================================

class ContractStatus(Enum):
    DRAFT = "draft"              # Being negotiated
    SIGNED = "signed"            # Both parties signed
    ACTIVE = "active"            # Being executed
    FULFILLED = "fulfilled"      # Successfully completed
    BREACHED = "breached"        # Terms violated
    DISPUTED = "disputed"        # In arbitration
    VOID = "void"                # Cancelled by mutual consent


class DisputeStatus(Enum):
    FILED = "filed"
    ARBITRATING = "arbitrating"
    RESOLVED = "resolved"
    ENFORCING = "enforcing"


class AssetClass(Enum):
    CURRENCY = "currency"
    COMMODITY = "commodity"
    REAL_PROPERTY = "real_property"
    INTELLECTUAL = "intellectual"
    SERVICE = "service"
    EQUITY = "equity"            # Ownership stake


# =============================================================================
# PROPERTY
# =============================================================================

@dataclass
class Property:
    """
    Absolutely owned property. The owner has complete control.
    Can be sold, rented, destroyed, or transferred.
    """
    id: str
    name: str
    asset_class: AssetClass
    value: float                           # Market value estimate
    owner: 'Sovereign' = None
    title_history: List[tuple] = field(default_factory=list)  # (owner_id, timestamp)
    encumbrances: List['Contract'] = field(default_factory=list)  # Liens, leases, etc.

    def transfer(self, to: 'Sovereign', price: float = 0) -> 'Contract':
        """Transfer ownership - creates a sale contract."""
        if self.owner and to:
            self.title_history.append((self.owner.id, int(time.time())))
            old_owner = self.owner
            self.owner = to
            if old_owner:
                old_owner.properties.remove(self)
            to.properties.append(self)
        return None  # Direct transfer, no contract needed for gifts


@dataclass
class Stake:
    """Ownership stake in a venture or another sovereign's enterprise."""
    id: str
    venture: 'Venture'
    holder: 'Sovereign'
    percentage: float              # 0.0 to 1.0
    acquired_at: int = field(default_factory=lambda: int(time.time()))
    acquisition_price: float = 0


# =============================================================================
# CONTRACTS
# =============================================================================

@dataclass
class ContractTerms:
    """Specific terms of a contract."""
    party_a_provides: str
    party_b_provides: str
    price: float = 0
    deadline: int = None
    penalties: Dict[str, float] = field(default_factory=dict)  # breach type -> penalty
    arbitrator: 'Sovereign' = None         # Who resolves disputes
    governing_law: str = "NAP"             # Non-Aggression Principle


@dataclass
class Contract:
    """
    Voluntary agreement between sovereigns.
    The ONLY source of obligation in the system.
    """
    id: str
    party_a: 'Sovereign'
    party_b: 'Sovereign'
    terms: ContractTerms
    status: ContractStatus = ContractStatus.DRAFT
    signed_by_a: bool = False
    signed_by_b: bool = False
    created_at: int = field(default_factory=lambda: int(time.time()))
    executed_at: int = None
    breach_record: str = None

    def sign(self, party: 'Sovereign') -> None:
        """Sign the contract."""
        if party.id == self.party_a.id:
            self.signed_by_a = True
        elif party.id == self.party_b.id:
            self.signed_by_b = True

        if self.signed_by_a and self.signed_by_b:
            self.status = ContractStatus.SIGNED

    def activate(self) -> None:
        """Begin contract execution."""
        if self.status == ContractStatus.SIGNED:
            self.status = ContractStatus.ACTIVE
            self.executed_at = int(time.time())

    def fulfill(self) -> None:
        """Mark contract as fulfilled."""
        self.status = ContractStatus.FULFILLED

    def breach(self, by: 'Sovereign', description: str) -> None:
        """Record a breach."""
        self.status = ContractStatus.BREACHED
        self.breach_record = f"{by.id}: {description}"

    def void_by_consent(self) -> None:
        """Both parties agree to cancel."""
        self.status = ContractStatus.VOID


@dataclass
class ServiceContract(Contract):
    """Contract for services rendered."""
    service_description: str = ""
    hourly_rate: float = 0
    hours_contracted: float = 0
    hours_delivered: float = 0


@dataclass
class SaleContract(Contract):
    """Contract for sale of property."""
    property_sold: Property = None
    sale_price: float = 0


# =============================================================================
# REPUTATION & ENFORCEMENT
# =============================================================================

@dataclass
class ReputationRecord:
    """
    Reputation is earned through contract fulfillment.
    It's the market mechanism for trust.
    """
    sovereign_id: str
    contracts_fulfilled: int = 0
    contracts_breached: int = 0
    disputes_won: int = 0
    disputes_lost: int = 0
    total_value_transacted: float = 0
    reviews: List[tuple] = field(default_factory=list)  # (reviewer_id, score, comment)

    @property
    def score(self) -> float:
        """Calculate reputation score (0-100)."""
        if self.contracts_fulfilled + self.contracts_breached == 0:
            return 50.0  # Neutral for new participants

        fulfillment_rate = self.contracts_fulfilled / (
            self.contracts_fulfilled + self.contracts_breached
        )
        dispute_modifier = (self.disputes_won - self.disputes_lost) * 2

        base_score = fulfillment_rate * 80 + 10
        return max(0, min(100, base_score + dispute_modifier))

    def add_review(self, reviewer_id: str, score: float, comment: str) -> None:
        self.reviews.append((reviewer_id, score, comment, int(time.time())))


@dataclass
class Dispute:
    """Dispute between parties - resolved by private arbitration."""
    id: str
    plaintiff: 'Sovereign'
    defendant: 'Sovereign'
    contract: Contract
    claim: str
    amount_claimed: float
    arbitrator: 'Sovereign'
    status: DisputeStatus = DisputeStatus.FILED
    ruling: str = None
    damages_awarded: float = 0
    filed_at: int = field(default_factory=lambda: int(time.time()))

    def rule(self, in_favor_of: 'Sovereign', damages: float, ruling: str) -> None:
        """Arbitrator makes ruling."""
        self.ruling = ruling
        self.damages_awarded = damages
        self.status = DisputeStatus.RESOLVED

        # Update reputation
        if in_favor_of.id == self.plaintiff.id:
            self.plaintiff.reputation.disputes_won += 1
            self.defendant.reputation.disputes_lost += 1
        else:
            self.defendant.reputation.disputes_won += 1
            self.plaintiff.reputation.disputes_lost += 1


@dataclass
class InsurancePolicy:
    """Private insurance against contract breach or property loss."""
    id: str
    holder: 'Sovereign'
    insurer: 'Sovereign'
    coverage_type: str
    coverage_amount: float
    premium: float                 # Per period
    deductible: float = 0
    active: bool = True


# =============================================================================
# SOVEREIGN (Self-owning individual)
# =============================================================================

class Sovereign:
    """
    Self-sovereign individual. Owns themselves absolutely.
    No obligations except those voluntarily contracted.
    """

    def __init__(self, id: str, initial_capital: float = 0):
        self.id = id
        self.currency: float = initial_capital
        self.properties: List[Property] = []
        self.stakes: List[Stake] = []
        self.contracts: List[Contract] = []
        self.reputation: ReputationRecord = ReputationRecord(sovereign_id=id)
        self.insurance_policies: List[InsurancePolicy] = []

        # Services offered (with prices)
        self.services: Dict[str, float] = {}  # service -> price

        # Private records
        self.transaction_log: List[Dict] = []

    @property
    def net_worth(self) -> float:
        """Total value of all assets."""
        property_value = sum(p.value for p in self.properties)
        stake_value = sum(s.percentage * s.venture.valuation for s in self.stakes)
        return self.currency + property_value + stake_value

    def offer_service(self, service: str, price: float) -> None:
        """Advertise a service at a price."""
        self.services[service] = price

    def create_property(self, name: str, asset_class: AssetClass, value: float) -> Property:
        """Create new property (through labor/creation)."""
        prop = Property(
            id=f"prop-{int(time.time())}-{self.id}",
            name=name,
            asset_class=asset_class,
            value=value,
            owner=self
        )
        self.properties.append(prop)
        return prop

    def draft_contract(self, with_party: 'Sovereign', terms: ContractTerms) -> Contract:
        """Draft a contract with another party."""
        contract = Contract(
            id=f"contract-{int(time.time())}-{self.id}-{with_party.id}",
            party_a=self,
            party_b=with_party,
            terms=terms
        )
        return contract

    def sign_contract(self, contract: Contract) -> None:
        """Sign a contract."""
        contract.sign(self)
        if contract.status == ContractStatus.SIGNED:
            self.contracts.append(contract)
            other = contract.party_b if contract.party_a.id == self.id else contract.party_a
            if contract not in other.contracts:
                other.contracts.append(contract)

    def pay(self, to: 'Sovereign', amount: float, memo: str = "") -> bool:
        """Transfer currency."""
        if self.currency < amount:
            return False
        self.currency -= amount
        to.currency += amount
        self._log("PAYMENT", to=to.id, amount=amount, memo=memo)
        return True

    def sell_property(self, prop: Property, to: 'Sovereign', price: float) -> Contract:
        """Sell property to another sovereign."""
        if prop not in self.properties:
            raise PropertyViolation(f"Don't own {prop.id}")

        terms = ContractTerms(
            party_a_provides=f"Property: {prop.name}",
            party_b_provides=f"Payment: {price}",
            price=price
        )
        contract = SaleContract(
            id=f"sale-{int(time.time())}",
            party_a=self,
            party_b=to,
            terms=terms,
            property_sold=prop,
            sale_price=price
        )
        return contract

    def execute_sale(self, contract: SaleContract) -> bool:
        """Execute a signed sale contract."""
        if contract.status != ContractStatus.SIGNED:
            return False

        buyer = contract.party_b
        seller = contract.party_a
        price = contract.sale_price
        prop = contract.property_sold

        if buyer.currency < price:
            contract.breach(buyer, "Insufficient funds")
            return False

        # Execute transfer
        buyer.pay(seller, price, f"Purchase of {prop.name}")
        prop.transfer(buyer)
        contract.fulfill()

        # Update reputations
        seller.reputation.contracts_fulfilled += 1
        buyer.reputation.contracts_fulfilled += 1
        seller.reputation.total_value_transacted += price
        buyer.reputation.total_value_transacted += price

        return True

    def hire(self, provider: 'Sovereign', service: str, hours: float = 1) -> ServiceContract:
        """Hire someone for a service."""
        if service not in provider.services:
            raise ValueError(f"{provider.id} doesn't offer {service}")

        rate = provider.services[service]
        terms = ContractTerms(
            party_a_provides=f"Service: {service} for {hours} hours",
            party_b_provides=f"Payment: {rate * hours}",
            price=rate * hours
        )
        contract = ServiceContract(
            id=f"service-{int(time.time())}",
            party_a=provider,
            party_b=self,
            terms=terms,
            service_description=service,
            hourly_rate=rate,
            hours_contracted=hours
        )
        return contract

    def file_dispute(self, against: 'Sovereign', contract: Contract,
                     claim: str, amount: float, arbitrator: 'Sovereign') -> Dispute:
        """File a dispute for arbitration."""
        dispute = Dispute(
            id=f"dispute-{int(time.time())}",
            plaintiff=self,
            defendant=against,
            contract=contract,
            claim=claim,
            amount_claimed=amount,
            arbitrator=arbitrator
        )
        contract.status = ContractStatus.DISPUTED
        return dispute

    def review(self, sovereign: 'Sovereign', score: float, comment: str) -> None:
        """Leave a review for another sovereign."""
        sovereign.reputation.add_review(self.id, score, comment)

    def _log(self, event: str, **data) -> None:
        self.transaction_log.append({
            "event": event,
            "timestamp": int(time.time()),
            **data
        })


# =============================================================================
# VENTURE (Voluntary association for profit)
# =============================================================================

class Venture:
    """
    Voluntary business association. Not a collective — a profit-seeking entity.
    Ownership is through equity stakes.
    """

    def __init__(self, name: str, founder: Sovereign, initial_capital: float = 0):
        self.id = f"venture-{name}-{int(time.time())}"
        self.name = name
        self.founder = founder
        self.treasury: float = initial_capital
        self.valuation: float = initial_capital
        self.stakeholders: Dict[str, Stake] = {}  # sovereign_id -> stake
        self.contracts: List[Contract] = []
        self.properties: List[Property] = []

        # Founder gets 100% initially
        stake = Stake(
            id=f"stake-{int(time.time())}",
            venture=self,
            holder=founder,
            percentage=1.0,
            acquisition_price=initial_capital
        )
        self.stakeholders[founder.id] = stake
        founder.stakes.append(stake)

    def issue_stake(self, to: Sovereign, percentage: float, price: float) -> Stake:
        """Issue new stake (dilutes existing)."""
        # Dilute existing stakes
        for stake in self.stakeholders.values():
            stake.percentage *= (1 - percentage)

        stake = Stake(
            id=f"stake-{int(time.time())}",
            venture=self,
            holder=to,
            percentage=percentage,
            acquisition_price=price
        )
        self.stakeholders[to.id] = stake
        to.stakes.append(stake)
        self.treasury += price
        self.valuation = self.treasury  # Simplified valuation

        return stake

    def distribute_profits(self, amount: float) -> Dict[str, float]:
        """Distribute profits to stakeholders proportionally."""
        distributions = {}
        for sovereign_id, stake in self.stakeholders.items():
            share = amount * stake.percentage
            stake.holder.currency += share
            distributions[sovereign_id] = share
        return distributions

    def hire_contractor(self, sovereign: Sovereign, service: str,
                        hours: float) -> ServiceContract:
        """Venture hires a contractor."""
        # Create a sovereign wrapper for the venture for contracting
        # In practice, a stakeholder signs on behalf
        pass  # Simplified - stakeholders contract directly


# =============================================================================
# MARKET (Price discovery and exchange)
# =============================================================================

class Market:
    """
    Decentralized market - just a bulletin board for offers and requests.
    No central authority, just information.
    """

    def __init__(self, name: str):
        self.name = name
        self.sell_orders: List[Dict] = []    # {sovereign, property, asking_price}
        self.buy_orders: List[Dict] = []     # {sovereign, asset_class, bid_price}
        self.service_listings: List[Dict] = []  # {sovereign, service, price}
        self.completed_transactions: List[Dict] = []

    def list_for_sale(self, seller: Sovereign, prop: Property, asking_price: float) -> None:
        """List property for sale."""
        self.sell_orders.append({
            "seller": seller,
            "property": prop,
            "asking_price": asking_price,
            "listed_at": int(time.time())
        })

    def post_buy_order(self, buyer: Sovereign, asset_class: AssetClass,
                       bid_price: float, description: str = "") -> None:
        """Post intent to buy."""
        self.buy_orders.append({
            "buyer": buyer,
            "asset_class": asset_class,
            "bid_price": bid_price,
            "description": description,
            "posted_at": int(time.time())
        })

    def list_service(self, provider: Sovereign, service: str, price: float) -> None:
        """List a service offering."""
        self.service_listings.append({
            "provider": provider,
            "service": service,
            "price": price,
            "listed_at": int(time.time())
        })

    def find_sellers(self, asset_class: AssetClass, max_price: float) -> List[Dict]:
        """Find sellers matching criteria."""
        return [
            order for order in self.sell_orders
            if order["property"].asset_class == asset_class
            and order["asking_price"] <= max_price
        ]

    def find_services(self, service_type: str, max_price: float) -> List[Dict]:
        """Find service providers."""
        return [
            listing for listing in self.service_listings
            if service_type.lower() in listing["service"].lower()
            and listing["price"] <= max_price
        ]

    def record_transaction(self, buyer: Sovereign, seller: Sovereign,
                           item: str, price: float) -> None:
        """Record completed transaction for price discovery."""
        self.completed_transactions.append({
            "buyer": buyer.id,
            "seller": seller.id,
            "item": item,
            "price": price,
            "timestamp": int(time.time())
        })

    def average_price(self, item: str, window: int = 86400) -> float:
        """Calculate average price for item type over time window."""
        cutoff = int(time.time()) - window
        relevant = [
            t["price"] for t in self.completed_transactions
            if item.lower() in t["item"].lower() and t["timestamp"] > cutoff
        ]
        return sum(relevant) / len(relevant) if relevant else 0


# =============================================================================
# EXAMPLE
# =============================================================================

def example():
    """Demonstration of libertarian-right protocol."""
    import json

    print("=" * 60)
    print("LIBERTARIAN-RIGHT PROTOCOL - MARKET ANARCHY DEMONSTRATION")
    print("=" * 60)

    # Create self-sovereign individuals
    alice = Sovereign(id="alice", initial_capital=10000)
    bob = Sovereign(id="bob", initial_capital=5000)
    charlie = Sovereign(id="charlie", initial_capital=2000)
    diana = Sovereign(id="diana", initial_capital=8000)

    print(f"\n1. SOVEREIGNS CREATED (self-owning individuals)")
    print(f"   Alice: ${alice.currency}")
    print(f"   Bob: ${bob.currency}")
    print(f"   Charlie: ${charlie.currency}")
    print(f"   Diana: ${diana.currency}")

    # Create a market
    market = Market(name="Free Market")

    # Alice creates property through labor
    software = alice.create_property(
        name="Accounting Software",
        asset_class=AssetClass.INTELLECTUAL,
        value=5000
    )

    print(f"\n2. PROPERTY CREATED (through labor)")
    print(f"   Alice created: {software.name}")
    print(f"   Value: ${software.value}")

    # Bob offers services
    bob.offer_service("Security Consulting", price=100)  # per hour
    bob.offer_service("Arbitration", price=200)

    print(f"\n3. SERVICES OFFERED")
    print(f"   Bob offers: {list(bob.services.keys())}")

    # Alice lists software for sale
    market.list_for_sale(alice, software, asking_price=6000)

    print(f"\n4. PROPERTY LISTED ON MARKET")
    print(f"   {software.name} for ${6000}")

    # Charlie wants to buy - creates contract
    sale_contract = alice.sell_property(software, charlie, price=5500)

    print(f"\n5. SALE CONTRACT DRAFTED")
    print(f"   Seller: {sale_contract.party_a.id}")
    print(f"   Buyer: {sale_contract.party_b.id}")
    print(f"   Price: ${sale_contract.sale_price}")

    # Both parties sign
    alice.sign_contract(sale_contract)
    charlie.sign_contract(sale_contract)

    print(f"\n6. CONTRACT SIGNED BY BOTH PARTIES")
    print(f"   Status: {sale_contract.status.value}")

    # Execute the sale
    success = alice.execute_sale(sale_contract)

    print(f"\n7. SALE EXECUTED")
    print(f"   Success: {success}")
    print(f"   Alice now has: ${alice.currency}")
    print(f"   Charlie now has: ${charlie.currency}")
    print(f"   Software owner: {software.owner.id}")

    # Reputation updated
    print(f"\n8. REPUTATION UPDATED")
    print(f"   Alice reputation: {alice.reputation.score:.1f}")
    print(f"   Charlie reputation: {charlie.reputation.score:.1f}")

    # Diana hires Bob for security consulting
    service_contract = diana.hire(bob, "Security Consulting", hours=10)
    bob.sign_contract(service_contract)
    diana.sign_contract(service_contract)
    service_contract.activate()

    print(f"\n9. SERVICE CONTRACT")
    print(f"   Diana hires Bob for Security Consulting")
    print(f"   Hours: {service_contract.hours_contracted}")
    print(f"   Total: ${service_contract.terms.price}")

    # Bob delivers, Diana pays
    diana.pay(bob, service_contract.terms.price, "Security consulting")
    service_contract.fulfill()
    bob.reputation.contracts_fulfilled += 1
    diana.reputation.contracts_fulfilled += 1

    print(f"\n10. SERVICE DELIVERED & PAID")
    print(f"    Bob now has: ${bob.currency}")
    print(f"    Diana now has: ${diana.currency}")

    # Diana leaves a review
    diana.review(bob, score=4.5, comment="Excellent security advice")

    print(f"\n11. REVIEW LEFT")
    print(f"    Bob's reviews: {len(bob.reputation.reviews)}")

    # Create a venture (business)
    venture = Venture(name="SecureTech", founder=bob, initial_capital=2000)

    print(f"\n12. VENTURE CREATED")
    print(f"    Name: {venture.name}")
    print(f"    Founder: {venture.founder.id}")
    print(f"    Founder stake: {venture.stakeholders[bob.id].percentage * 100}%")

    # Alice invests
    stake = venture.issue_stake(alice, percentage=0.3, price=3000)

    print(f"\n13. INVESTMENT MADE")
    print(f"    Alice invested: ${stake.acquisition_price}")
    print(f"    Alice stake: {stake.percentage * 100}%")
    print(f"    Bob stake now: {venture.stakeholders[bob.id].percentage * 100}%")
    print(f"    Venture treasury: ${venture.treasury}")

    # Distribute profits
    profits = venture.distribute_profits(1000)

    print(f"\n14. PROFITS DISTRIBUTED")
    for sovereign_id, share in profits.items():
        print(f"    {sovereign_id}: ${share:.2f}")

    # Dispute example - Charlie claims software doesn't work
    arbitrator = bob  # Bob offers arbitration services
    dispute = charlie.file_dispute(
        against=alice,
        contract=sale_contract,
        claim="Software has critical bugs",
        amount=2000,
        arbitrator=arbitrator
    )

    print(f"\n15. DISPUTE FILED")
    print(f"    Plaintiff: {dispute.plaintiff.id}")
    print(f"    Defendant: {dispute.defendant.id}")
    print(f"    Claim: {dispute.claim}")
    print(f"    Arbitrator: {dispute.arbitrator.id}")

    # Arbitrator rules
    dispute.rule(
        in_favor_of=alice,
        damages=0,
        ruling="Software meets contract specifications"
    )

    print(f"\n16. ARBITRATION RULING")
    print(f"    Ruling: {dispute.ruling}")
    print(f"    In favor of: alice")
    print(f"    Damages: ${dispute.damages_awarded}")

    # Final standings
    print(f"\n17. FINAL NET WORTH")
    for sovereign in [alice, bob, charlie, diana]:
        print(f"    {sovereign.id}: ${sovereign.net_worth:.2f} "
              f"(reputation: {sovereign.reputation.score:.1f})")

    print("\n" + "=" * 60)
    print("KEY PRINCIPLES DEMONSTRATED:")
    print("=" * 60)
    print("""
    • Self-sovereignty — each individual owns themselves
    • Absolute property — created through labor, freely traded
    • Voluntary contracts — the ONLY source of obligation
    • No state — no taxes, no regulations, no central authority
    • Private arbitration — disputes resolved by chosen arbitrator
    • Reputation markets — trust earned through performance
    • Free markets — prices discovered through supply/demand
    • Profit motive — ventures exist to create value
    • Non-Aggression — only rule is don't initiate force
    """)


if __name__ == "__main__":
    example()
