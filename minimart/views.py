from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login as auth_login, authenticate
from django.contrib.auth.decorators import login_required
from .models import Product

# Signup View
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'minimart/signup.html', {'form': form})

# Login View
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            return redirect('main_page')
    else:
        form = AuthenticationForm()
    return render(request, 'minimart/login.html', {'form': form})

# Main Page (Product Listing)
@login_required
def main_page(request):
    products = Product.objects.all()
    return render(request, 'minimart/home.html', {'products': products})

# Add to Cart
@login_required
# Add to cart with quantity logic
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})  # This must be a dict

    # If cart is accidentally stored as a list, reset it to dict
    if not isinstance(cart, dict):
        cart = {}

    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart
    return redirect('view_cart')

def decrease_quantity(request, product_id):
    cart = request.session.get('cart', {})

    if not isinstance(cart, dict):
        cart = {}

    if str(product_id) in cart:
        if cart[str(product_id)] > 1:
            cart[str(product_id)] -= 1
        else:
            del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('view_cart')

# View Cart
@login_required
# View Cart with total
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_products = []
    total_price = 0

    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        item_total = product.price * qty
        total_price += item_total
        cart_products.append({
            'id': product.id,
            'name': product.name,
            'price': product.price,
            'quantity': qty,
            'total': item_total
        })

    return render(request, 'minimart/cart.html', {'cart_products': cart_products, 'total_price': total_price})


# Remove from Cart
@login_required
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', [])
    if product_id in cart:
        cart.remove(product_id)
        request.session['cart'] = cart
    return redirect('view_cart')

# Checkout (simple page)
@login_required
def checkout_view(request):
    # You can add payment logic later
    request.session['cart'] = {}  # Empty the cart after checkout
    return render(request, 'minimart/thank_you.html')
def thank_you_view(request):
    return render(request, 'minimart/thank_you.html')
