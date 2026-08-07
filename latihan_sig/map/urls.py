from django.urls import path
from . import views

urlpatterns = [
    path('', views.input_data, name='home'),  
    path('input/', views.input_data, name='input'),
    path('edit/<int:id>/', views.edit_data, name='edit_data'),
    path('hapus/', views.hapus_data, name='hapus_data'),
    path('map/', views.map, name='map'),

    path('update-warna/', views.update_warna, name='update_warna'),
    path('data-peta/', views.data_peta, name='data_peta'),
    path('api/geometri/', views.api_geometri_list, name='api_geometri_list'),
    path('api/geometri/<int:pk>/', views.api_geometri_detail, name='api_geometri_detail'),
]