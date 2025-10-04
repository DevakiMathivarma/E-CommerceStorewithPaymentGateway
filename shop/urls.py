from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('category/<slug:slug>/', views.product_list, name='product_list'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pid>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:pid>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment/verify/', views.payment_verify, name='payment_verify'),
    path('order/<int:oid>/invoice/', views.invoice_pdf, name='invoice_pdf'),
    path('success/<int:oid>/', views.success, name='success'),
]
