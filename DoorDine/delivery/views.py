from tkinter import Menu

from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
import razorpay
from django.conf import settings
from .models import Customer, Restaurant, Item, Cart, Order, OrderItem
# Create your views here.
def index(request):
    return render(request,'delivery/index.html')

def open_signup(request):
    return  render(request,'delivery/signup.html')

def signup(request):
    if request.method=='POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')
        try:
            Customer.objects.get(username=username)
            return render(request, 'delivery/signin.html')
        except:
            Customer.objects.create(
                username = username,
                password = password,
                email = email,
                mobile = mobile,
                address = address,
            )
    return render(request, 'delivery/signin.html')

def open_signin(request):
    return  render(request,'delivery/signin.html')

def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

    try:
        Customer.objects.get(username = username, password = password)
        if username == 'admin':
            return render(request, 'delivery/admin_home.html')
        else:
            restaurantList=Restaurant.objects.all()
            #create a session for the user
            request.session['username'] = username  # Store the username in the session
            request.session['password'] = password  # Store the password in the session
            return render(request, 'delivery/customer_home.html',{"restaurantList":restaurantList,"username" : username})

    except Customer.DoesNotExist:
        return render(request, 'delivery/fail.html')

def open_add_restaurant(request):
    return render(request,'delivery/add_restaurant.html')

def add_restaurant(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')
        
        try:
            Restaurant.objects.get(name = name)
            return HttpResponse("Duplicate restaurant!")
        except:
            Restaurant.objects.create(
                name = name,
                picture = picture,
                cuisine = cuisine,
                rating = rating,
            )
    return render(request, 'delivery/admin_home.html')

def open_show_restaurant(request):
    restaurantList = Restaurant.objects.all()
    return render(request, 'delivery/show_restaurant.html',{"restaurantList" : restaurantList})

def open_update_restaurant(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    return render(request, 'delivery/update_restaurant.html', {"restaurant" : restaurant})

def update_restaurant(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')
        
        restaurant.name = name
        restaurant.picture = picture
        restaurant.cuisine = cuisine
        restaurant.rating = rating

        restaurant.save()

    restaurantList = Restaurant.objects.all()
    return render(request, 'delivery/show_restaurant.html',{"restaurantList" : restaurantList})

def delete_restaurant(request,restaurant_id):
    restaurant=Restaurant.objects.get(id=restaurant_id)
    restaurant.delete()

    restaurantList=Restaurant.objects.all()
    return render(request,'delivery/show_restaurant.html',{'restaurantList':restaurantList})

def open_update_menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    itemList = restaurant.items.all()
    return render(request, 'delivery/update_menu.html',{"itemList" : itemList, "restaurant" : restaurant})


def update_menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        vegeterian = request.POST.get('vegeterian') == 'on'
        picture = request.POST.get('picture')
        
        try:
            Item.objects.get(name = name)
            return HttpResponse("Duplicate item!")
        except:
            Item.objects.create(
                restaurant = restaurant,
                name = name,
                description = description,
                price = price,
                vegeterian = vegeterian,
                picture = picture,
            )
    return redirect('open_show_restaurant')


def delete_menu_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    restaurant_id = item.restaurant.id
    item.delete()
    return redirect('open_update_menu', restaurant_id)

def open_orders(request):
    orders = Order.objects.all().order_by('-created_at').prefetch_related('items__item')
    return render(request, 'delivery/admin-orders.html', {'orders': orders, 'status_choices': Order.STATUS_CHOICES})

def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
    return redirect('open_orders')


def profile(request, username):
    customer = get_object_or_404(Customer, username=username)
    return render(request, 'delivery/profile.html', {'customer': customer})

def edit_profile(request, username):
    customer = get_object_or_404(Customer, username=username)
    context = {'customer': customer}

    if request.method == 'POST':
        customer.email = request.POST.get('email', '').strip()
        customer.mobile = request.POST.get('mobile', '').strip()
        customer.address = request.POST.get('address', '').strip()
        customer.save()
        context['success'] = True

    return render(request, 'delivery/edit-profile.html', context)


def search(request, username):
    if 'username' not in request.session or request.session['username'] != username:
        return redirect('open_signin')

    query = request.GET.get('q', '').strip()

    if not query:
        restaurantList = Restaurant.objects.all()
        return render(request, 'delivery/customer_home.html',
                      {"restaurantList": restaurantList, "username": username})

    # 1) If the query matches a restaurant name, go straight to that
    #    restaurant's own menu page (e.g. searching "Spice Villa").
    restaurant_match = Restaurant.objects.filter(name__iexact=query).first()
    if not restaurant_match:
        restaurant_match = Restaurant.objects.filter(name__icontains=query).first()

    if restaurant_match:
        return redirect('view_menu', restaurant_match.id, username)

    # 2) Otherwise treat the query as a dish or cuisine keyword
    #    (e.g. "biriyani") and collect every restaurant that has a match,
    #    either in their menu items or their cuisine tag.
    restaurant_ids = set(
        Item.objects.filter(name__icontains=query).values_list('restaurant_id', flat=True)
    )
    restaurant_ids.update(
        Restaurant.objects.filter(cuisine__icontains=query).values_list('id', flat=True)
    )

    restaurantList = Restaurant.objects.filter(id__in=restaurant_ids)

    return render(request, 'delivery/search_results.html', {
        "restaurantList": restaurantList,
        "username": username,
        "query": query,
    })

def view_menu(request, restaurant_id, username):
    if 'username' not in request.session or request.session['username'] != username:
        return redirect('open_signin')  # Redirect to signin if the user is not logged in
    restaurant = Restaurant.objects.get(id = restaurant_id)
    itemList = restaurant.items.all()
    #itemList = Item.objects.all()
    return render(request, 'delivery/customer_view_menu.html',{"itemList" : itemList,"restaurant" : restaurant, "username":username})

def add_to_cart(request, item_id, username):
    customer = get_object_or_404(Customer, username=username)
    item = get_object_or_404(Item, id=item_id)
    cart, created = Cart.objects.get_or_create(customer=customer)

    replace = request.GET.get('replace') == 'true'

    existing_items = cart.items.all()
    if existing_items.exists():
        existing_restaurant = existing_items.first().restaurant
        if existing_restaurant.id != item.restaurant.id:
            if not replace:
                return JsonResponse({
                    'status': 'conflict',
                    'restaurant_name': existing_restaurant.name,
                })
            cart.items.clear()

    cart.items.add(item)
    return JsonResponse({'status': 'ok', 'item_name': item.name})

def show_cart(request, username):
    if 'username' not in request.session or request.session['username'] != username:
        return redirect('open_signin') 
    customer = Customer.objects.get(username = username)
    cart = Cart.objects.filter(customer=customer).first()
    items = cart.items.all() if cart else []
    total_price = cart.total_price() if cart else 0

    return render(request, 'delivery/cart.html',{"itemList" : items, "total_price" : total_price, "username":username})


def remove_from_cart(request, item_id, username):
    customer = get_object_or_404(Customer, username=username)
    cart = get_object_or_404(Cart, customer=customer)
    item = get_object_or_404(Item, id=item_id)
    cart.items.remove(item)
    return redirect('show_cart', username=username)


from django.shortcuts import render, get_object_or_404
from django.conf import settings
import razorpay

# Checkout View
def checkout(request, username):
    customer = get_object_or_404(
        Customer,
        username=username
    )

    cart = get_object_or_404(
        Cart,
        customer=customer
    )

    # Cart contains Item objects directly
    total_price = sum(
        item.price
        for item in cart.items.all()
    )

    # Convert INR to paise
    amount_paise = int(total_price * 100)

    razorpay_client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    payment_order = razorpay_client.order.create({
        'amount': amount_paise,
        'currency': 'INR',
        'payment_capture': 1
    })

    return render(
        request,
        'delivery/checkout.html',
        {
            'username': username,
            'total_price': total_price,
            'amount_paise': amount_paise,
            'order_id': payment_order['id'],
            'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        }
    )

# Orders Page
def orders(request, username):

    customer = get_object_or_404(
        Customer,
        username=username
    )

    customer_orders = Order.objects.filter(
        customer=customer
    ).prefetch_related(
        'items__item'
    ).order_by(
        '-created_at'
    )

    return render(
        request,
        'delivery/orders.html',
        {
            'username': username,
            'customer': customer,
            'orders': customer_orders,
        }
    )


def payment_success(request, username):

    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Invalid request method.'
        }, status=400)

    try:
        customer = get_object_or_404(
            Customer,
            username=username
        )

        razorpay_payment_id = request.POST.get(
            'razorpay_payment_id'
        )

        razorpay_order_id = request.POST.get(
            'razorpay_order_id'
        )

        razorpay_signature = request.POST.get(
            'razorpay_signature'
        )

        if not razorpay_payment_id:
            return JsonResponse({
                'success': False,
                'message': 'Payment ID is missing.'
            }, status=400)

        if not razorpay_order_id:
            return JsonResponse({
                'success': False,
                'message': 'Razorpay Order ID is missing.'
            }, status=400)

        if not razorpay_signature:
            return JsonResponse({
                'success': False,
                'message': 'Payment signature is missing.'
            }, status=400)

        # Razorpay client
        razorpay_client = razorpay.Client(
            auth=(
                settings.RAZORPAY_KEY_ID,
                settings.RAZORPAY_KEY_SECRET
            )
        )

        # Verify Razorpay signature
        razorpay_client.utility.verify_payment_signature({
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_order_id': razorpay_order_id,
            'razorpay_signature': razorpay_signature
        })

        # Get customer's cart
        cart = get_object_or_404(
            Cart,
            customer=customer
        )

        cart_items = list(cart.items.all())

        if not cart_items:
            return JsonResponse({
                'success': False,
                'message': 'Cart is empty.'
            }, status=400)

        # Calculate total
        total_amount = sum(
            item.price
            for item in cart_items
        )

        # Create the Order
        order = Order.objects.create(
            customer=customer,
            razorpay_order_id=razorpay_order_id,
            razorpay_payment_id=razorpay_payment_id,
            total_amount=total_amount
        )

        # Create OrderItem records
        for item in cart_items:

            OrderItem.objects.create(
                order=order,
                item=item,
                quantity=1,
                price=item.price
            )

        # Clear cart AFTER order has been saved
        cart.items.clear()

        return JsonResponse({
            'success': True,
            'message': 'Payment verified and order created.',
            'order_id': order.id
        })

    except razorpay.errors.SignatureVerificationError:

        return JsonResponse({
            'success': False,
            'message': 'Payment verification failed.'
        }, status=400)

    except Exception as e:

        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)