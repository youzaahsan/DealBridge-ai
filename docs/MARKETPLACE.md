# Marketplace

## Catalog and discovery

The marketplace starts with categories and seller-created products. Products can have images, key/value attributes, stock, condition, location, delivery options, public price, and a seller-only minimum negotiable price. Deleting through the API archives a product by changing its status.

Only active products are returned by public search. Initial categories are seeded when none exist, and demo sellers/products can also be seeded.

## Buyer requirement to match

A signed-in user creates a buyer request with natural-language text. The system analyses missing requirement fields and calculates matches against active products not owned by the buyer. Results contain an overall score, factor scores, and textual reasons.

## Offer and negotiation lifecycle

```mermaid
stateDiagram-v2
    [*] --> pending: Seller creates offer
    pending --> countered: Buyer/seller counters
    countered --> countered: Further counter
    pending --> rejected: Participant rejects
    countered --> rejected: Participant rejects
    pending --> accepted: Buyer accepts
    countered --> accepted: Buyer accepts
    accepted --> [*]: Deal created
    rejected --> [*]
```

Only a seller can create an offer, and only for their own product and another user's eligible request. The offer validates stock at creation. Participants (or an admin) can counter, message, or reject. The implementation records offer history and negotiation messages, and creates in-app notifications.

## Deal and order lifecycle

When the buyer accepts an offer, the system checks inventory and creates an immutable deal snapshot with monetary fields and a commission record. It sets the offer to accepted and the buyer request to `deal_closed`.

Creating an order requires the deal buyer (or admin), has order/deal and optional idempotency-key checks, locks/rechecks inventory where supported, decrements stock, creates an order item and delivery record, and associates the commission.

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> confirmed
    pending --> cancelled
    pending --> failed
    confirmed --> processing
    confirmed --> cancelled
    processing --> shipped
    processing --> cancelled
    shipped --> delivered
    shipped --> returned
    delivered --> completed
    delivered --> returned
    returned --> refunded
```

Non-admin callers can only use these defined transitions; cancellation restores ordered inventory. Admins bypass the transition-table check in the current implementation.

## Payments, delivery, reviews, and disputes

- The buyer can record one payment with `cod`, `bank_transfer`, or `online` method. This creates a local payment record, not a payment-provider charge.
- A signed webhook request can mark the payment complete and order confirmed. It stores an idempotent event.
- Sellers/admins update delivery records. `picked_up`/`in_transit` marks the order shipped; `delivered` marks it delivered.
- Each buyer or seller may leave one review for the other after delivery/completion.
- Either order participant can open a dispute; an admin can resolve it.

## Notifications and admin operations

Notifications are in-app database records. There is no email, SMS, push, or real-time websocket delivery. Admins can view aggregate counts/financial metrics, recent audit records, users, and set users active/inactive.
