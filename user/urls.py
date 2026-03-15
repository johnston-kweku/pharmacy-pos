from django.urls import path
from . import views

app_name = 'user'
urlpatterns = [
    path('', views.RoleLoginView.as_view(), name='login'),
    path('create_user/', views.create_user, name='create_user'),
    path('logout/', views.logout_view, name='logout'),
    path('users/manage', views.manage_users, name='manage'),
    path('users/toggle/<int:user_id>/', views.toggle_user_active, name='toggle_user'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user')
]
