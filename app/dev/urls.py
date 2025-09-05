from django.urls import path
from dev import views

app_name = 'management'

urlpatterns = [
    path("room/create/", views.room_create_management_only, name="listing_create"),
    path("create/generate-bills/", views.generate_monthly_bills_page, name="generate_bills_page"),

    # 
    path('update/fix-price/', views.fix_wrong_prices, name='fix_price'),
]