from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Count, Q, Avg
from datetime import datetime, timedelta
import calendar
import json

from .models import Habit, HabitLog
from .forms import CustomUserCreationForm, HabitForm, HabitLogForm

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    today = timezone.now().date()
    user_habits = Habit.objects.filter(user=request.user, is_active=True)
    
    # Today's habits
    today_habits = [habit for habit in user_habits if habit.is_due_today]
    
    # Get completion status for today
    today_logs = HabitLog.objects.filter(
        habit__in=today_habits,
        date=today
    )
    
    # Create dictionary for quick lookup
    completion_status = {}
    for log in today_logs:
        completion_status[log.habit.id] = log.completed
    
    # Prepare habits with completion status
    habits_with_status = []
    for habit in today_habits:
        habits_with_status.append({
            'habit': habit,
            'completed': completion_status.get(habit.id, False),
            'log_id': next((log.id for log in today_logs if log.habit.id == habit.id), None)
        })
    
    # Statistics
    total_habits = user_habits.count()
    completed_today = sum(1 for habit in habits_with_status if habit['completed'])
    
    # Recent activity
    recent_logs = HabitLog.objects.filter(
        habit__user=request.user,
        completed=True
    ).order_by('-date')[:10]
    
    context = {
        'habits_with_status': habits_with_status,
        'total_habits': total_habits,
        'completed_today': completed_today,
        'completion_percentage': (completed_today / total_habits * 100) if total_habits > 0 else 0,
        'recent_logs': recent_logs,
        'today': today,
    }
    return render(request, 'habits/dashboard.html', context)

class HabitListView(LoginRequiredMixin, ListView):
    model = Habit
    template_name = 'habits/habit_list.html'
    context_object_name = 'habits'
    
    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user).order_by('-created_at')

class HabitCreateView(LoginRequiredMixin, CreateView):
    model = Habit
    form_class = HabitForm
    template_name = 'habits/habit_form.html'
    success_url = reverse_lazy('habit_list')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Habit created successfully!')
        return super().form_valid(form)

class HabitUpdateView(LoginRequiredMixin, UpdateView):
    model = Habit
    form_class = HabitForm
    template_name = 'habits/habit_form.html'
    success_url = reverse_lazy('habit_list')
    
    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)
    
    def form_valid(self, form):
        messages.success(self.request, 'Habit updated successfully!')
        return super().form_valid(form)

class HabitDeleteView(LoginRequiredMixin, DeleteView):
    model = Habit
    template_name = 'habits/habit_confirm_delete.html'
    success_url = reverse_lazy('habit_list')
    
    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Habit deleted successfully!')
        return super().delete(request, *args, **kwargs)

@login_required
def toggle_habit_completion(request, habit_id):
    if request.method == 'POST':
        habit = get_object_or_404(Habit, id=habit_id, user=request.user)
        today = timezone.now().date()
        
        # Get or create log for today
        log, created = HabitLog.objects.get_or_create(
            habit=habit,
            date=today,
            defaults={'completed': False}
        )
        
        # Toggle completion
        log.completed = not log.completed
        log.save()
        
        return JsonResponse({
            'success': True,
            'completed': log.completed,
            'streak': habit.get_current_streak(),
            'message': f'Habit marked as {"completed" if log.completed else "incomplete"}!'
        })
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

@login_required
def calendar_view(request):
    habit_id = request.GET.get('habit_id')
    year = request.GET.get('year', timezone.now().year)
    month = request.GET.get('month', timezone.now().month)
    
    habits = Habit.objects.filter(user=request.user, is_active=True)
    selected_habit = None
    
    if habit_id:
        selected_habit = get_object_or_404(habits, id=habit_id)
    
    # Get calendar data
    cal = calendar.Calendar()
    month_days = cal.monthdayscalendar(int(year), int(month))
    
    # Get completion data for the month
    start_date = datetime(int(year), int(month), 1).date()
    if int(month) == 12:
        end_date = datetime(int(year) + 1, 1, 1).date() - timedelta(days=1)
    else:
        end_date = datetime(int(year), int(month) + 1, 1).date() - timedelta(days=1)
    
    completion_data = {}
    if selected_habit:
        logs = HabitLog.objects.filter(
            habit=selected_habit,
            date__gte=start_date,
            date__lte=end_date,
            completed=True
        )
        completion_data = {log.date: True for log in logs}
    else:
        # Get data for all habits
        for habit in habits:
            logs = HabitLog.objects.filter(
                habit=habit,
                date__gte=start_date,
                date__lte=end_date,
                completed=True
            )
            for log in logs:
                if log.date not in completion_data:
                    completion_data[log.date] = []
                completion_data[log.date].append(habit.id)
    
    context = {
        'habits': habits,
        'selected_habit': selected_habit,
        'year': int(year),
        'month': int(month),
        'month_name': calendar.month_name[int(month)],
        'month_days': month_days,
        'completion_data': completion_data,
        'today': timezone.now().date(),
    }
    return render(request, 'habits/calendar.html', context)

@login_required
def progress_view(request):
    habits = Habit.objects.filter(user=request.user, is_active=True)
    
    # Get date range for the last 30 days
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=29)
    
    # Get completion data for the last 30 days
    progress_data = []
    daily_completion = {}
    
    for i in range(30):
        current_date = start_date + timedelta(days=i)
        total_due = 0
        completed = 0
        
        for habit in habits:
            if habit.is_due_today or (habit.start_date <= current_date <= (habit.end_date or end_date)):
                if habit.frequency == 'daily' or (habit.frequency == 'weekly' and current_date.weekday() == habit.start_date.weekday()):
                    total_due += 1
                    log = HabitLog.objects.filter(habit=habit, date=current_date, completed=True).first()
                    if log:
                        completed += 1
        
        completion_rate = (completed / total_due * 100) if total_due > 0 else 0
        daily_completion[current_date.strftime('%Y-%m-%d')] = completion_rate
        progress_data.append({
            'date': current_date,
            'completed': completed,
            'total': total_due,
            'percentage': completion_rate
        })
    
    # Calculate overall statistics
    total_completed = sum(item['completed'] for item in progress_data)
    total_possible = sum(item['total'] for item in progress_data)
    overall_percentage = (total_completed / total_possible * 100) if total_possible > 0 else 0
    completed_today = progress_data[-1]['completed'] if progress_data else 0
    
    # Weekly statistics
    weekly_stats = {}
    for item in progress_data:
        week_num = item['date'].isocalendar()[1]
        if week_num not in weekly_stats:
            weekly_stats[week_num] = {'completed': 0, 'total': 0}
        weekly_stats[week_num]['completed'] += item['completed']
        weekly_stats[week_num]['total'] += item['total']
    
    context = {
        'habits': habits,
        'progress_data': progress_data,
        'daily_completion': json.dumps(daily_completion),
        'overall_percentage': overall_percentage,
        'completed_today': completed_today,
        'weekly_stats': json.dumps(weekly_stats),
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'habits/progress.html', context)
