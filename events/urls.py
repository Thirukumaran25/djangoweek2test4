from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import EventListView, EventDetailView, EventUpdateView, EventDeleteView

urlpatterns = [
    path('', EventListView.as_view(), name='event_list'),
    path('event/create/', views.create_event, name='create_event'),
    path('event/<int:pk>/', EventDetailView.as_view(), name='event_detail'),
    path('event/<int:pk>/update/', EventUpdateView.as_view(), name='update_event'),
    path('event/<int:pk>/delete/', EventDeleteView.as_view(), name='delete_event'),
    path('event/<int:pk>/register/', views.register_for_event, name='register_for_event'),
    path('event/<int:pk>/unregister/', views.unregister_from_event, name='unregister_from_event'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='event_list'), name='logout'),
]