# 13. HR Questions & Project Behavioral Questions

These questions test your soft skills, problem-solving mindset, and ability to work in a team.

### Q1: What was the most challenging part of building OrganicMart?
**Ideal Answer:** "The most challenging part was integrating Razorpay and handling the AJAX cart. Initially, I thought checking for payment success on the frontend was enough, but I learned about signature verification to prevent spoofing. It forced me to read deep into security documentation. For the cart, dealing with Javascript async `fetch` requests while keeping the Django session state in sync was tough, but it taught me how to bridge frontend and backend seamlessly."

### Q2: Why did you build an E-commerce platform instead of a simple blog?
**Ideal Answer:** "I wanted a project that mimics real-world business complexity. A blog mostly deals with simple CRUD operations. An E-commerce platform forced me to learn about relational databases (Users, Carts, Orders, Products), state management, third-party API integration (payments), and security (CSRF, Authentication). It proves I can handle business logic."

### Q3: What would you do differently if you built this project again?
**Ideal Answer:** "I would implement Test-Driven Development (TDD) from day one. I spent a lot of time manually clicking through the checkout process to test my Razorpay integration. If I had written automated tests using `pytest` or Django's `TestCase`, it would have saved me hours of manual debugging."

### Q4: Are you open to working with other frameworks like FastAPI or Node.js?
**Ideal Answer:** "Absolutely. While I love Django for its 'batteries-included' approach and rapid development, I understand that different problems require different tools. Once you understand the core concepts of web architecture (Routing, ORM, Middleware, Authentication), picking up a new syntax or framework is just a matter of reading the documentation."
