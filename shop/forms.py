from django import forms

class CheckoutForm(forms.Form):
    name = forms.CharField(max_length=120)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20)
    address = forms.CharField(widget=forms.Textarea(attrs={"rows":3}))
    city = forms.CharField(max_length=80)
    pincode = forms.CharField(max_length=10)
