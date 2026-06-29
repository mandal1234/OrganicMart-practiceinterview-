# 01. Project Overview

## What is OrganicMart?
OrganicMart is a production-ready, full-stack E-Commerce web application built using the Django framework. It serves as a digital marketplace specifically designed to connect organic farmers and verified sellers directly with health-conscious consumers.

## Business Objectives
1. **Direct Farmer-to-Consumer (F2C):** Eliminate middlemen in the organic food supply chain.
2. **Authenticity:** Provide a platform where sellers can upload organic certification (handled via `SellerProfile` and `Product.organic_certification_image`).
3. **Seamless Checkout:** Integrate Razorpay for smooth, secure payments in India.

## Technical Objectives
1. **Monolithic Architecture:** Built using Django 5 to ensure a single, easily deployable codebase.
2. **API Readiness:** Integrated Django REST Framework (DRF) and Simple JWT to serve a future mobile application.
3. **Dynamic Frontend:** Used vanilla JavaScript (Fetch API) combined with Django templates to provide a modern, reload-free cart experience.
4. **Security & Performance:** Implemented WhiteNoise for static file serving, Dotenv for environment variables, and Gunicorn as the WSGI server.

## Key Features
* Custom User Authentication with Roles (Customer, Seller, Admin)
* Dynamic Shopping Cart with AJAX updates
* Coupon & Discount Management
* Razorpay Payment Gateway integration with signature verification
* RESTful APIs secured with JWT
* Seller Dashboard & Order Tracking
* Blog & Newsletter Subscription
* WYSIWYG Editor (CKEditor) for rich product descriptions
