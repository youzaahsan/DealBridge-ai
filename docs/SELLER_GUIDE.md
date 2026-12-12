# Seller Guide

## 1. Account capability

New registrations are created with seller permission by default. Sign in, then use `/seller/dashboard` in the UI or a Bearer/cookie-authenticated API request.

## 2. Create and manage products

Use `/seller/add-product` or `POST /products`. Product creation requires title, description, category ID, and price; it also supports stock, condition, brand/model/SKU, warranty, location, delivery options, images, attributes, and a private minimum price.

Only you (or an admin) can update or archive your listing. Archiving changes status to `archived`, removing it from public active-product search. Your `private_min_price` is intentionally omitted from public/buyer product responses.

## 3. Respond to buyer requests

Your dashboard displays recent requests not owned by you. Submit an offer only for your own in-stock product and another buyer's eligible request. Include offered price, quantity, delivery cost, optional validity date, and message.

## 4. Negotiate and fulfil

Offer participants can counter and exchange negotiation messages. When the buyer accepts, a deal and commission record are created; you receive an in-app notification. You can view related deals/orders and update delivery details as the seller.

Delivery updates can add a tracking number, courier, shipping fee, estimated delivery, and delivery status. Updating to `picked_up`/`in_transit` marks the order shipped; `delivered` marks the order delivered.

## 5. Reviews and disputes

After an order reaches delivered or completed, you can review the buyer once. You can also open a dispute for an order in which you participate; dispute resolution is an administrator action.

## Limitations

Seller verification workflow, external storefront integrations, product file upload endpoints, external courier booking, payout processing, and seller analytics beyond admin aggregate metrics are not currently implemented.
