from django.urls import path
from dev import views

app_name = 'management'

urlpatterns = [
    path("room/create/", views.room_create_management_only, name="listing_create"),
]