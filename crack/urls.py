from django.urls import path
from . import views

app_name = 'crack'
urlpatterns = [
    path('manager/dashboard/', views.manager_dashboard, name='manager'),
    path('wholesaler/dashboard/', views.wholesaler_dashboard, name='wholesaler'),
    path('retailer/dashboard/', views.retailer_dashboard, name='retailer'),
    path('drugs/list/', views.drug_list, name='drug_list'),
    path('drugs/list/w/r', views.drug_list_2, name='drug_list_2'),
    path('drug/add/', views.bulk_add_drug, name='add_drug'),
    path('drug/delete/', views.delete_drug, name='delete_drug'),
    path('drug/sale/', views.sales_view, name='sales'),
    path('sale/receipt/<int:sale_id>/', views.receipt_view, name='receipt')
]