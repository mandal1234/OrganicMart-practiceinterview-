# 12. Interviewer Cross Questions (Roleplay)

This document contains tough follow-up questions interviewers ask to break your initial answer and test the depth of your knowledge.

### Scenario 1: The Race Condition
**Interviewer:** "You mentioned the cart adds items using AJAX. What if two users add the last remaining apple to their cart at the exact same millisecond?"
**Ideal Response:** "That's a classic Race Condition. Checking `if product.stock > 0` in Python isn't thread-safe. I would solve this using Database-Level Locking. In Django's ORM, I would use `select_for_update()` inside a `transaction.atomic()` block. This forces the database to lock the product row until the first transaction finishes, making the second request wait and eventually fail since the stock will become 0."

### Scenario 2: Payment Security
**Interviewer:** "Razorpay redirects the user to a success page. Can't a hacker just manually navigate to your success URL to fake a payment?"
**Ideal Response:** "No, they cannot. I do not trust the frontend's success URL. When Razorpay processes a payment, it returns a `razorpay_signature` along with the payment ID. My Django backend takes the original `order_id` and the `payment_id`, hashes them using my secret `RAZORPAY_API_SECRET`, and verifies if it exactly matches the signature provided. If a hacker fakes the URL, they won't have a valid signature because they don't know my server's secret key."

### Scenario 3: Database Optimization
**Interviewer:** "OrganicMart has 100,000 products now. The homepage is taking 5 seconds to load. How do you fix it?"
**Ideal Response:** "First, I'd check for the N+1 query problem using Django Debug Toolbar and ensure I'm using `select_related` or `prefetch_related`. Second, I'd ensure fields frequently queried (like `is_active` or `category_id`) have Database Indexes (`db_index=True`). If queries are already optimized, I would implement Caching (like Redis) for the homepage so Django doesn't have to hit the database for every single request."
