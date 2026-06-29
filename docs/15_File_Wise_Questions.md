# 15. File-Wise Interview Questions

This section breaks down questions based on specific files in your Django project.

## `config/settings.py`
**Q: What is the purpose of `INSTALLED_APPS`?**
A: It tells Django which applications (both built-in like `admin`, third-party like `rest_framework`, and local like `apps.products`) are active in this project. Django will only look for models, templates, and static files in these apps.

**Q: Explain the `MIDDLEWARE` array.**
A: Middleware is a series of hooks that process requests and responses globally. The order matters immensely. For example, `SessionMiddleware` must come before `AuthenticationMiddleware` because authentication relies on session data.

**Q: How do you handle sensitive data in settings?**
A: I use `python-dotenv` to load environment variables. Instead of writing `SECRET_KEY = "my_secret"`, I write `SECRET_KEY = os.getenv('SECRET_KEY')`.

## `config/urls.py`
**Q: What is the difference between `path()` and `include()`?**
A: `path()` routes a URL to a specific view function. `include()` delegates a portion of the URL tree to another app's `urls.py` file, promoting modularity.

## `apps/*/models.py`
**Q: When defining a `ForeignKey`, why is `on_delete` required?**
A: It tells the database what to do if the referenced object is deleted. For a CartItem, `on_delete=models.CASCADE` makes sense (if Cart dies, Item dies). For an Order, `on_delete=models.SET_NULL` is better so past receipts aren't deleted if a Seller deletes their account.

**Q: What is the `__str__` method?**
A: It defines the human-readable string representation of the model object, which is heavily used in the Django Admin panel.

## `apps/*/views.py`
**Q: Explain the difference between `render()` and `redirect()`.**
A: `render()` combines a template with a context dictionary and returns an HTML response. `redirect()` returns an HTTP 302 response, telling the browser to make a brand new GET request to a different URL.

**Q: Why use `get_object_or_404` instead of `Model.objects.get()`?**
A: If `get()` fails to find a record, it raises a `DoesNotExist` exception, resulting in an ugly 500 Server Error. `get_object_or_404` safely catches it and returns a standard HTTP 404 Not Found page.

## `apps/api/serializers.py`
**Q: What does a ModelSerializer do?**
A: It automatically generates a set of fields based on the Model, creates default `create()` and `update()` methods, and handles translating complex ORM objects into JSON.
