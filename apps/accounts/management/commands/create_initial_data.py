"""
create_initial_data.py – Management command to seed demo data.

Usage:
    python manage.py create_initial_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from django.core.files import File
import os


class Command(BaseCommand):
    help = 'Seeds the database with initial demo data.'

    def handle(self, *args, **options):
        from apps.accounts.models import User, SellerProfile
        from apps.products.models import Category, Product, ProductImage
        from apps.blog.models import BlogCategory, Post

        BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        MEDIA_PRODUCTS = os.path.join(BASE, 'media', 'products')

        self.stdout.write(self.style.MIGRATE_HEADING('\n[*] Seeding OrganicMart demo data...\n'))

        # ── Superuser ──────────────────────────────────────────────────────────
        if not User.objects.filter(email='admin@organicmart.com').exists():
            User.objects.create_superuser(
                username='admin', email='admin@organicmart.com',
                password='Admin@1234', role='ADMIN',
                first_name='Super', last_name='Admin',
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Superuser: admin@organicmart.com / Admin@1234'))
        else:
            self.stdout.write(self.style.WARNING('  [SKIP] Superuser already exists'))

        # ── Seller ────────────────────────────────────────────────────────────
        if not User.objects.filter(email='seller@organicmart.com').exists():
            seller = User.objects.create_user(
                username='green_farms', email='seller@organicmart.com',
                password='Seller@1234', role='SELLER',
                first_name='Green', last_name='Farms',
            )
            SellerProfile.objects.create(
                user=seller, business_name='Green Farms Organics',
                organic_certification_number='OC-2024-GF-001', is_approved=True,
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Seller: seller@organicmart.com / Seller@1234'))
        else:
            seller = User.objects.get(email='seller@organicmart.com')
            self.stdout.write(self.style.WARNING('  [SKIP] Seller already exists'))

        # ── Customer ──────────────────────────────────────────────────────────
        if not User.objects.filter(email='customer@organicmart.com').exists():
            User.objects.create_user(
                username='john_customer', email='customer@organicmart.com',
                password='Customer@1234', role='CUSTOMER',
                first_name='John', last_name='Doe',
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Customer: customer@organicmart.com / Customer@1234'))

        # ── Categories ────────────────────────────────────────────────────────
        cats_data = [
            ('Fresh Vegetables', 'Farm-fresh certified organic vegetables'),
            ('Fresh Fruits', 'Seasonal organic fruits directly from farmers'),
            ('Dairy & Eggs', 'Organic dairy products and free-range eggs'),
            ('Grains & Pulses', 'Whole organic grains, pulses and cereals'),
            ('Herbs & Spices', 'Pure dried organic herbs and ground spices'),
            ('Natural Sweeteners', 'Raw honey, jaggery and natural sweeteners'),
        ]
        categories = {}
        for name, desc in cats_data:
            cat, created = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={'name': name, 'description': desc, 'is_active': True}
            )
            categories[name] = cat
            if created:
                self.stdout.write(self.style.SUCCESS(f'  [OK] Category: {name}'))

        # ── Products ──────────────────────────────────────────────────────────
        products_data = [
            {
                'name': 'Organic Spinach Bunch',
                'category': 'Fresh Vegetables',
                'description': 'Farm-fresh organic spinach leaves packed with iron and vitamins. Grown without synthetic pesticides or fertilizers on certified organic farms.',
                'ingredients': 'Spinach (Spinacia oleracea) – 100% Organic',
                'benefits': 'Rich in iron and calcium\nHigh in Vitamin K and folate\nPowerful anti-oxidant properties\nSupports bone and heart health',
                'price': '45.00', 'discount_price': '39.00', 'stock': 150, 'sku': 'VEG-SPIN-001',
                'image': 'organic_spinach.png',
            },
            {
                'name': 'Organic Alphonso Mangoes (1 kg)',
                'category': 'Fresh Fruits',
                'description': 'Premium GI-certified Alphonso mangoes from Ratnagiri, Maharashtra. Naturally ripened, no artificial chemicals. The King of Mangoes!',
                'ingredients': 'Alphonso Mango – 100% Organic',
                'benefits': 'Rich in Vitamin C and A\nNatural energy booster\nSupports digestion\nPowerful antioxidant',
                'price': '350.00', 'stock': 60, 'sku': 'FRT-MANGO-001',
                'image': 'organic_mangoes.png',
            },
            {
                'name': 'Organic Turmeric Powder (200g)',
                'category': 'Herbs & Spices',
                'description': 'Stone-ground organic turmeric from certified farms in Kerala. High curcumin content (5%+), pure, potent and golden. No additives.',
                'ingredients': 'Organic Turmeric (Curcuma longa) – 100% Pure',
                'benefits': 'Powerful anti-inflammatory\nBoosts immunity naturally\nSupports liver detox\nNatural antioxidant powerhouse',
                'price': '120.00', 'discount_price': '99.00', 'stock': 200, 'sku': 'HRB-TRM-001',
                'image': 'organic_turmeric.png',
            },
            {
                'name': 'Organic Cherry Tomatoes (500g)',
                'category': 'Fresh Vegetables',
                'description': 'Sweet and juicy organic cherry tomatoes grown in greenhouse farms. Bursting with natural flavour, no pesticides, perfect for salads.',
                'ingredients': 'Cherry Tomatoes (Solanum lycopersicum) – 100% Organic',
                'benefits': 'Rich in lycopene\nHigh in Vitamin C\nSupports heart health\nLow calorie superfood',
                'price': '85.00', 'discount_price': '69.00', 'stock': 120, 'sku': 'VEG-TOM-001',
                'image': 'organic_tomatoes.png',
            },
            {
                'name': 'Raw Organic Forest Honey (500g)',
                'category': 'Natural Sweeteners',
                'description': 'Unprocessed raw honey harvested from wild forest beehives in the Western Ghats. Cold-extracted, no heating, retains all natural enzymes.',
                'ingredients': 'Raw Wild Forest Honey – 100% Pure & Unprocessed',
                'benefits': 'Natural antibacterial properties\nRich in enzymes and antioxidants\nBoosts immunity\nNatural energy source',
                'price': '499.00', 'discount_price': '429.00', 'stock': 80, 'sku': 'SWT-HON-001',
                'image': 'organic_honey.png',
            },
        ]

        for p_data in products_data:
            img_file = p_data.pop('image', None)
            cat_name = p_data.pop('category')
            cat = categories.get(cat_name)
            if not cat:
                continue

            if Product.objects.filter(sku=p_data['sku']).exists():
                self.stdout.write(self.style.WARNING(f'  [SKIP] Product exists: {p_data["name"]}'))
                continue

            product = Product.objects.create(seller=seller, category=cat, is_active=True, **p_data)

            # Attach product image if available
            if img_file:
                img_path = os.path.join(MEDIA_PRODUCTS, img_file)
                if os.path.exists(img_path):
                    with open(img_path, 'rb') as f:
                        product_img = ProductImage(product=product, alt_text=product.name)
                        product_img.image.save(f'products/{img_file}', File(f), save=True)

            self.stdout.write(self.style.SUCCESS(f'  [OK] Product: {product.name}'))

        # ── Blog ──────────────────────────────────────────────────────────────
        blog_cat, _ = BlogCategory.objects.get_or_create(
            slug='organic-living', defaults={'name': 'Organic Living'})
        blog_cat2, _ = BlogCategory.objects.get_or_create(
            slug='health-wellness', defaults={'name': 'Health & Wellness'})

        posts = [
            {
                'slug': 'why-choose-organic',
                'title': 'Why Choose Organic? 7 Science-Backed Reasons',
                'category': blog_cat,
                'meta_description': 'Discover 7 science-backed reasons why organic food is better for your health.',
                'content': '''<h2>The Organic Revolution</h2>
<p>Organic food has moved from a niche market to mainstream grocery stores, and for good reason. Here are seven science-backed reasons why going organic is one of the best decisions you can make for your health and the planet.</p>
<h3>1. Fewer Pesticides</h3>
<p>Organic farming prohibits synthetic pesticides. Studies show organic produce has significantly lower pesticide residues, protecting your family from harmful chemicals.</p>
<h3>2. Higher Antioxidant Levels</h3>
<p>Research published in the British Journal of Nutrition found organic crops contain up to <strong>60% more key antioxidants</strong> than conventionally grown produce.</p>
<h3>3. No GMOs</h3>
<p>Organic certification prohibits genetically modified organisms, giving you food in its most natural form.</p>
<h3>4. Better for the Environment</h3>
<p>Organic farming promotes biodiversity, improves soil health, reduces water pollution and lowers carbon emissions.</p>
<h3>5. Supports Local Farmers</h3>
<p>Buying organic supports small-scale certified farmers who invest in sustainable practices.</p>
<h3>6. Better Taste</h3>
<p>Many consumers report that organic produce simply tastes better — richer flavour because plants grow at a natural pace.</p>
<h3>7. Animal Welfare</h3>
<p>Organic standards require higher animal welfare standards — no routine antibiotics or growth hormones.</p>
<p><strong>Start your organic journey today with OrganicMart!</strong></p>''',
            },
            {
                'slug': 'benefits-of-turmeric',
                'title': 'Golden Spice: 10 Health Benefits of Organic Turmeric',
                'category': blog_cat2,
                'meta_description': 'Explore 10 powerful health benefits of organic turmeric backed by science.',
                'content': '''<h2>The Golden Healer</h2>
<p>Turmeric has been used in Ayurvedic medicine for over 4,000 years. Modern science is now confirming what ancient healers always knew. Here are 10 proven health benefits.</p>
<h3>1. Powerful Anti-Inflammatory</h3>
<p>Curcumin, the active compound in turmeric, matches the effectiveness of some anti-inflammatory drugs — without the side effects.</p>
<h3>2. Boosts Brain Function</h3>
<p>Curcumin increases levels of BDNF (brain-derived neurotrophic factor), which may delay or reverse brain diseases.</p>
<h3>3. Supports Heart Health</h3>
<p>Improves the function of the endothelium (lining of blood vessels) and reduces inflammation and oxidation.</p>
<h3>4. Fights Depression</h3>
<p>A controlled trial showed curcumin was as effective as Prozac in alleviating symptoms of depression.</p>
<h3>5. Anti-Cancer Properties</h3>
<p>Can contribute to the death of cancerous cells and reduce angiogenesis (growth of new blood vessels in tumours).</p>
<p><em>Shop our premium <strong>Organic Turmeric Powder</strong> on OrganicMart today!</em></p>''',
            },
        ]
        for post_data in posts:
            if not Post.objects.filter(slug=post_data['slug']).exists():
                Post.objects.create(
                    author=User.objects.filter(is_superuser=True).first(),
                    is_published=True,
                    publish_date=timezone.now(),
                    **post_data
                )
                self.stdout.write(self.style.SUCCESS(f'  [OK] Blog post: {post_data["title"][:50]}'))

        # ── Coupons ─────────────────────────────────────────────────────────────
        from apps.orders.models import Coupon
        from datetime import timedelta
        demo_coupons = [
            {'code': 'ORGANIC10',  'description': '10% off on all orders',
             'discount_type': 'PERCENTAGE', 'discount_value': 10,
             'min_order_amount': 200, 'max_discount': 100,
             'usage_limit': 100, 'valid_from': timezone.now(),
             'valid_to': timezone.now() + timedelta(days=365)},
            {'code': 'FIRST50',    'description': 'Rs.50 flat discount for new customers',
             'discount_type': 'FLAT', 'discount_value': 50,
             'min_order_amount': 300, 'max_discount': None,
             'usage_limit': 500, 'valid_from': timezone.now(),
             'valid_to': timezone.now() + timedelta(days=365)},
            {'code': 'FREESHIP',   'description': 'Free shipping on orders above Rs.200',
             'discount_type': 'FLAT', 'discount_value': 60,
             'min_order_amount': 200, 'max_discount': None,
             'usage_limit': 200, 'valid_from': timezone.now(),
             'valid_to': timezone.now() + timedelta(days=365)},
        ]
        for c in demo_coupons:
            if not Coupon.objects.filter(code=c['code']).exists():
                Coupon.objects.create(**c)
                self.stdout.write(self.style.SUCCESS(f'  [OK] Coupon: {c["code"]} — {c["description"]}'))

        # ── Done ──────────────────────────────────────────────────────────────
        self.stdout.write(self.style.SUCCESS('\n[DONE] Demo data seeding complete!\n'))
        self.stdout.write(self.style.HTTP_INFO('  Home:      http://127.0.0.1:8000/'))
        self.stdout.write(self.style.HTTP_INFO('  Shop:      http://127.0.0.1:8000/products/'))
        self.stdout.write(self.style.HTTP_INFO('  Blog:      http://127.0.0.1:8000/blog/'))
        self.stdout.write(self.style.HTTP_INFO('  Admin:     http://127.0.0.1:8000/admin/'))
        self.stdout.write(self.style.HTTP_INFO('  Dashboard: http://127.0.0.1:8000/dashboard/'))
        self.stdout.write(self.style.HTTP_INFO('  API:       http://127.0.0.1:8000/api/'))
        self.stdout.write(self.style.WARNING('\n  Admin Login: admin@organicmart.com / Admin@1234'))
        self.stdout.write(self.style.WARNING('  Coupons: ORGANIC10, FIRST50, FREESHIP\n'))

