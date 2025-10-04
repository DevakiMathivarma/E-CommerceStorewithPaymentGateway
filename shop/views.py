from decimal import Decimal
from django.conf import settings
from django.http import JsonResponse, HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt

import razorpay

from .models import Category, Product, Order, OrderItem
from .forms import CheckoutForm
from .utils import generate_invoice_pdf

# ---- Session cart helpers ----
def _get_cart(request):
    return request.session.get('cart', {})

def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True

def index(request):
    cats = Category.objects.all().prefetch_related('products')
    return render(request, 'index.html', { 'cats': cats })

def product_list(request, slug):
    cat = get_object_or_404(Category, slug=slug)
    return render(request, 'product_list.html', { 'cat': cat, 'products': cat.products.filter(is_active=True) })

def cart_view(request):
    cart = _get_cart(request)
    items, subtotal = [], Decimal('0.00')
    for pid, qty in cart.items():
        product = get_object_or_404(Product, id=int(pid))
        qty = int(qty)
        line_total = product.price * qty
        items.append({ 'product': product, 'qty': qty, 'line_total': line_total })
        subtotal += line_total
    return render(request, 'cart.html', { 'items': items, 'subtotal': subtotal })

def cart_add(request, pid):
    cart = _get_cart(request)
    cart[str(pid)] = cart.get(str(pid), 0) + 1
    _save_cart(request, cart)
    return redirect('cart')

def cart_remove(request, pid):
    cart = _get_cart(request)
    if str(pid) in cart:
        del cart[str(pid)]
        _save_cart(request, cart)
    return redirect('cart')

def checkout(request):
    cart = _get_cart(request)
    if not cart:
        return redirect('cart')

    items, subtotal = [], Decimal('0.00')
    for pid, qty in cart.items():
        product = get_object_or_404(Product, id=int(pid))
        qty = int(qty)
        line_total = product.price * qty
        items.append((product, qty, line_total))
        subtotal += line_total

    gst_amount = (Decimal(str(settings.GST_RATE)) * subtotal).quantize(Decimal('0.01'))
    total = (subtotal + gst_amount).quantize(Decimal('0.01'))

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                pincode=form.cleaned_data['pincode'],
                subtotal=subtotal,
                gst_amount=gst_amount,
                total=total,
            )
            for product, qty, _ in items:
                OrderItem.objects.create(order=order, product=product, qty=qty, price=product.price)

            # Razorpay order
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            rzp_order = client.order.create({
                'amount': int(total * 100),  # paise
                'currency': 'INR',
                'payment_capture': 1
            })
            order.razorpay_order_id = rzp_order['id']
            order.save()

            # show payment button
            context = {
                'order': order,
                'rzp_key': settings.RAZORPAY_KEY_ID,
                'amount_paise': int(total * 100),
            }
            return render(request, 'checkout.html', context)
    else:
        form = CheckoutForm()

    return render(request, 'checkout.html', {
        'form': form,
        'items': items,
        'subtotal': subtotal,
        'gst_amount': gst_amount,
        'total': total,
        'rzp_key': settings.RAZORPAY_KEY_ID,
    })

@csrf_exempt
def payment_verify(request):
    if request.method != 'POST':
        raise Http404()
    data = request.POST
    rzp_order_id = data.get('razorpay_order_id')
    payment_id = data.get('razorpay_payment_id')
    signature = data.get('razorpay_signature')

    order = get_object_or_404(Order, razorpay_order_id=rzp_order_id)
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': rzp_order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        })
        order.paid = True
        order.save()
        # Clear cart
        request.session['cart'] = {}
        request.session.modified = True
        return redirect('success', oid=order.id)
    except razorpay.errors.SignatureVerificationError:
        return JsonResponse({'status': 'failed', 'reason': 'signature invalid'}, status=400)

def invoice_pdf(request, oid):
    order = get_object_or_404(Order, id=oid, paid=True)
    pdf = generate_invoice_pdf(order)
    resp = HttpResponse(pdf, content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'
    return resp

def success(request, oid):
    order = get_object_or_404(Order, id=oid)
    return render(request, 'success.html', { 'order': order })
