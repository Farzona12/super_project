from django.urls import path
from .views import *

urlpatterns = [
    path('transactions/', transactions_list_create, name='transactions_list'),
    path('transactions/summary/', summary_view, name='summary'),
    path('transactions/create/', transactions_list_create, name='transaction_create'),
    path('transactions/<int:pk>/', transaction_detail, name='transaction_detail'),
    path('transactions/<int:pk>/update/', transaction_update, name='transaction_update'),
    path('transactions/<int:pk>/delete/', transaction_delete, name='transaction_delete'),
    path('transactions/<int:pk>/delete/confirm/', transaction_delete_confirm, name='transaction_delete_confirm'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
]
