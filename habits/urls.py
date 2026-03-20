from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('habits/', views.HabitListView.as_view(), name='habit_list'),
    path('habits/create/', views.HabitCreateView.as_view(), name='habit_create'),
    path('habits/<int:pk>/edit/', views.HabitUpdateView.as_view(), name='habit_edit'),
    path('habits/<int:pk>/delete/', views.HabitDeleteView.as_view(), name='habit_delete'),
    path('habits/<int:habit_id>/toggle/', views.toggle_habit_completion, name='toggle_habit_completion'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('progress/', views.progress_view, name='progress'),
]
