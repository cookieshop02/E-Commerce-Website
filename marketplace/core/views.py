from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from .models import Product, ProductImage, SavedProduct, Cart, CartItem, Order, OrderItem
from .forms import ProductForm

# ---------------- AUTHENTICATION ----------------

def home(request):
    return render(request, 'core/home.html')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! You can now login.")
            return redirect('login')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = UserCreationForm()
    return render(request, 'core/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
    return render(request, 'core/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


# ---------------- PRODUCT VIEWS ----------------

@login_required
def buy(request):
    products = Product.objects.filter(type__in=['buy', 'both'])
    return render(request, 'core/buy.html', {'products': products})


@login_required
def rent(request):
    products = Product.objects.filter(type__in=['rent', 'both'])
    return render(request, 'core/rent.html', {'products': products})


@login_required
def upload(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        files = request.FILES.getlist('images')
        if form.is_valid():
            product = form.save(commit=False)
            product.owner = request.user
            product.save()
            for f in files[:5]:
                ProductImage.objects.create(product=product, image=f)
            return redirect('profile')
    else:
        form = ProductForm()
    return render(request, 'core/upload.html', {'form': form})


@login_required
def profile(request):
    my_products = Product.objects.filter(owner=request.user)
    saved_products = SavedProduct.objects.filter(user=request.user).select_related('product')
    context = {
        'my_products': my_products,
        'saved_products': saved_products,
    }
    return render(request, 'core/profile.html', context)


@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, owner=request.user)
    if request.method == "POST":
        product.delete()
        return redirect('profile')
    return render(request, 'core/confirm_delete.html', {'product': product})


@login_required
def save_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.owner != request.user:  # Prevent saving own product
        SavedProduct.objects.get_or_create(user=request.user, product=product)
    return redirect('buy')


@login_required
def unsave_product(request, product_id):
    saved = SavedProduct.objects.filter(user=request.user, product_id=product_id)
    if saved.exists():
        saved.delete()
    return redirect('profile')


# ---------------- CART SYSTEM ----------------

@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    items = cart.items.all()
    total = cart.total_price()
    return render(request, 'core/cart.html', {'items': items, 'total': total})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)

    # Determine if user chose rent or buy
    buy_type = request.GET.get('type', 'buy')  # default to buy if not provided
    is_rent = True if buy_type == 'rent' else False

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product, is_rent=is_rent)
    if not created:
        cart_item.quantity += 1
    cart_item.save()

    return redirect('cart_detail')

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return redirect('cart_detail')


# ---------------- CHECKOUT (basic) ----------------

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Cart, CartItem, Order, OrderItem

@login_required
def checkout(request):
    cart = Cart.objects.get(user=request.user)
    items = CartItem.objects.filter(cart=cart)

    total_amount = sum(
        (item.product.price_rent if item.is_rent else item.product.price_buy) * item.quantity
        for item in items
    )

    if request.method == "POST":
        # Directly go to payment success (mock)
        return redirect('payment_success')

    return render(request, 'core/checkout.html', {
        'cart': cart,
        'items': items,
        'total': total_amount
    })

#my orders-------------------------------
@login_required
def my_orders(request):
    #orders = Order.objects.filter(user=request.user).order_by('-created_at')
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')
    return render(request, 'core/my_orders.html', {'orders': orders})

from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

@login_required
def payment_success(request):
    cart = Cart.objects.get(user=request.user)
    items = CartItem.objects.filter(cart=cart)

    # Calculate total
    total_amount = 0
    for item in items:
        price = item.product.price_rent if item.is_rent else item.product.price_buy
        total_amount += price * item.quantity

    # Create order with total
    order = Order.objects.create(user=request.user, total_amount=total_amount, status='Order Received')

    # Create order items
    for item in items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            is_rent=item.is_rent,
            price=item.product.price_rent if item.is_rent else item.product.price_buy
        )

    # Clear cart
    items.delete()

    return render(request, 'core/payment_success.html', {'order': order})

# views.py
from .models import Product

def product_detail(request, pk):
    product = Product.objects.get(pk=pk)
    return render(request, 'product_detail.html', {'product': product})

from django.shortcuts import redirect

@login_required
def buy_product_detail(request, pk):
    # Redirect to the buy page and scroll to the product
    return redirect(f'/buy/#product-{pk}')

@login_required
def rent_product_detail(request, pk):
    # Redirect to the rent page and scroll to the product
    return redirect(f'/rent/#product-{pk}')
