from enum import Enum
from decimal import Decimal

class UserRole(str, Enum):
    GUEST = "guest"
    BUYER = "buyer"
    SELLER = "seller"
    ADMIN = "admin"

class ProductCondition(str, Enum):
    NEW = "new"
    USED = "used"
    REFURBISHED = "refurbished"
    OPEN_BOX = "open_box"

class ProductStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"

class BuyerRequestStatus(str, Enum):
    OPEN = "open"
    MATCHED = "matched"
    NEGOTIATING = "negotiating"
    DEAL_CLOSED = "deal_closed"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

class OfferStatus(str, Enum):
    PENDING = "pending"
    COUNTERED = "countered"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
    WITHDRAWN = "withdrawn"

class DealStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"
    RETURNED = "returned"
    REFUNDED = "refunded"

class PaymentMethod(str, Enum):
    COD = "cod"
    BANK_TRANSFER = "bank_transfer"
    ONLINE = "online"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class DeliveryStatus(str, Enum):
    PENDING = "pending"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    RETURNED = "returned"
    FAILED = "failed"

class DisputeStatus(str, Enum):
    OPEN = "open"
    UNDER_REVIEW = "under_review"
    RESOLVED_BUYER = "resolved_buyer"
    RESOLVED_SELLER = "resolved_seller"
    DISMISSED = "dismissed"

class NotificationType(str, Enum):
    NEW_OFFER = "new_offer"
    COUNTER_OFFER = "counter_offer"
    OFFER_ACCEPTED = "offer_accepted"
    OFFER_REJECTED = "offer_rejected"
    DEAL_CREATED = "deal_created"
    ORDER_STATUS = "order_status"
    PAYMENT_UPDATE = "payment_update"
    DELIVERY_UPDATE = "delivery_update"
    REVIEW_RECEIVED = "review_received"
    DISPUTE_UPDATE = "dispute_update"
    SECURITY_ALERT = "security_alert"

# Default marketplace commission rate is 3% (0.03)
DEFAULT_COMMISSION_RATE = Decimal("0.03")

# Matching Engine Default Weights
DEFAULT_WEIGHT_RELEVANCE = Decimal("0.35")
DEFAULT_WEIGHT_PRICE = Decimal("0.25")
DEFAULT_WEIGHT_SELLER_TRUST = Decimal("0.15")
DEFAULT_WEIGHT_CONDITION = Decimal("0.10")
DEFAULT_WEIGHT_LOCATION = Decimal("0.10")
DEFAULT_WEIGHT_AVAILABILITY = Decimal("0.05")
