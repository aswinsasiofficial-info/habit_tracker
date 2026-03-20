from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import datetime

class Habit(models.Model):
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES, default='daily')
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Habits'
    
    def __str__(self):
        return f"{self.title} ({self.user.username})"
    
    @property
    def is_due_today(self):
        today = timezone.now().date()
        if self.frequency == 'daily':
            return today >= self.start_date and (not self.end_date or today <= self.end_date)
        elif self.frequency == 'weekly':
            # For weekly habits, check if today is the same day of week as start date
            return today.weekday() == self.start_date.weekday() and today >= self.start_date
        return False
    
    def get_current_streak(self):
        """Calculate current streak of consecutive completions"""
        logs = self.habitlogs.filter(completed=True).order_by('-date')
        if not logs:
            return 0
        
        streak = 0
        current_date = timezone.now().date()
        
        for log in logs:
            if log.date == current_date:
                streak += 1
                current_date -= datetime.timedelta(days=1)
            elif log.date == current_date - datetime.timedelta(days=1):
                streak += 1
                current_date -= datetime.timedelta(days=1)
            else:
                break
        
        return streak
    
    def get_longest_streak(self):
        """Calculate longest streak in the history"""
        logs = self.habitlogs.filter(completed=True).order_by('date')
        if not logs:
            return 0
        
        longest_streak = 0
        current_streak = 0
        last_date = None
        
        for log in logs:
            if last_date is None or log.date == last_date + datetime.timedelta(days=1):
                current_streak += 1
            else:
                current_streak = 1
            
            longest_streak = max(longest_streak, current_streak)
            last_date = log.date
        
        return longest_streak

class HabitLog(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='habitlogs')
    date = models.DateField(default=timezone.now)
    completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['habit', 'date']
        verbose_name_plural = 'Habit Logs'
    
    def __str__(self):
        status = "✓" if self.completed else "✗"
        return f"{self.habit.title} - {self.date} {status}"
