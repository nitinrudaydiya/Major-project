# LocalFix MySQL Database Schema (`localfix_db`)

All **15 tables** use InnoDB, `utf8mb4`, primary keys, foreign keys with explicit `ON DELETE` rules, check/unique constraints, lookup indexes, and `created_at` / `updated_at` timestamps.

| # | Table | Purpose | Key Foreign Keys |
|---|---|---|---|
| 1 | `users` | Core accounts (`customer`, `provider`, `admin`) & password reset tokens | — |
| 2 | `customer_profiles` | Extended customer details (avatar, DOB, preferred city) | `user_id` -> `users.id` |
| 3 | `provider_profiles` | Business profile, approval status, average rating & review count | `user_id` -> `users.id` |
| 4 | `provider_documents` | Uploaded ID proof, certificates, licenses & verification status | `provider_id` -> `provider_profiles.id` |
| 5 | `categories` | Dynamic service categories (14 seeded categories) | — |
| 6 | `services` | Provider-listed services, pricing, discounts, duration & ratings | `category_id` -> `categories.id`, `provider_id` -> `provider_profiles.id` |
| 7 | `service_images` | Primary & gallery images per service | `service_id` -> `services.id` |
| 8 | `addresses` | Saved customer service locations with default flag | `user_id` -> `users.id` |
| 9 | `bookings` | Scheduled customer orders with status & financial totals | `customer_id` -> `users.id`, `provider_id` -> `provider_profiles.id`, `address_id` -> `addresses.id` |
| 10 | `booking_items` | Line-item price & title snapshot per booking | `booking_id` -> `bookings.id`, `service_id` -> `services.id` |
| 11 | `payments` | Online Test Mode & Cash on Delivery transaction records | `booking_id` -> `bookings.id` |
| 12 | `reviews` | Verified 1–5 star ratings linked 1:1 to completed bookings | `booking_id` -> `bookings.id`, `service_id` -> `services.id`, `customer_id` -> `users.id`, `provider_id` -> `provider_profiles.id` |
| 13 | `complaints` | Customer support tickets resolved by admins | `booking_id` -> `bookings.id`, `customer_id` -> `users.id`, `resolved_by` -> `users.id` |
| 14 | `chat_sessions` | AI assistant conversation threads | `user_id` -> `users.id` (nullable for guests) |
| 15 | `chat_messages` | Individual user & assistant turns with metadata JSON | `session_id` -> `chat_sessions.id` |
