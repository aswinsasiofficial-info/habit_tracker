# Habit Tracker

A full-stack web application for tracking daily habits and building consistency, built with Django and Bootstrap.

## Features

### Core Functionality
- **User Authentication**: Registration, login, logout with secure password hashing
- **Habit Management**: Create, edit, delete habits with customizable schedules
- **Daily Tracking**: Mark habits as complete with AJAX-powered interface
- **Streak System**: Automatic calculation of current and longest streaks
- **Calendar View**: Visual representation of habit completion history
- **Progress Analytics**: Charts and statistics showing completion trends

### Technical Features
- **Django MTV Architecture**: Clean separation of models, templates, and views
- **Responsive Design**: Mobile-friendly interface using Bootstrap 5
- **AJAX Integration**: Real-time updates without page reloads
- **Data Visualization**: Chart.js integration for progress tracking
- **Security**: CSRF protection, user data isolation, proper authentication

## Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd "Habit Tracker2"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start the development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Open your browser and go to `http://127.0.0.1:8000`
   - Register a new account or use the admin credentials

## Usage

### Getting Started
1. **Register an account** or log in with existing credentials
2. **Create your first habit** using the "New Habit" button
3. **Track daily progress** by checking off completed habits
4. **Monitor your progress** through the dashboard and analytics

### Habit Creation
- **Title**: Name of your habit
- **Description**: Optional details about the habit
- **Frequency**: Daily or weekly repetition
- **Start Date**: When to begin tracking
- **End Date**: Optional end date for the habit

### Dashboard Features
- **Today's Habits**: Shows habits due for completion today
- **Progress Overview**: Daily completion percentage
- **Quick Actions**: Easy navigation to different features
- **Recent Activity**: Latest habit completions

### Analytics
- **Calendar View**: Monthly overview with completion indicators
- **Progress Charts**: 30-day completion trends
- **Statistics**: Overall performance metrics
- **Habit Breakdown**: Individual habit performance

## Project Structure

```
habit_tracker/
├── manage.py                 # Django management script
├── requirements.txt         # Python dependencies
├── README.md                # Project documentation
├── habit_tracker/          # Main Django project
│   ├── settings.py         # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI configuration
├── habits/                 # Habit tracking app
│   ├── models.py          # Habit and HabitLog models
│   ├── views.py           # Application views
│   ├── forms.py           # Django forms
│   ├── urls.py            # App URL configuration
│   ├── admin.py           # Django admin configuration
│   ├── templates/         # HTML templates
│   └── static/           # CSS and JavaScript files
├── templates/             # Base templates
│   ├── base.html         # Main template structure
│   └── registration/     # Authentication templates
└── static/               # Global static files
    ├── css/             # Stylesheets
    ├── js/              # JavaScript files
    └── img/             # Images
```

## Models

### Habit
- **title**: Habit name
- **description**: Optional details
- **frequency**: Daily or weekly
- **start_date**: When tracking begins
- **end_date**: Optional end date
- **user**: Foreign key to User model
- **is_active**: Active status

### HabitLog
- **habit**: Foreign key to Habit
- **date**: Completion date
- **completed**: Boolean completion status
- **notes**: Optional notes
- **unique_together**: Prevents duplicate entries

## Security Features

- **User Isolation**: Users can only access their own habits
- **CSRF Protection**: All forms include CSRF tokens
- **Password Hashing**: Secure password storage
- **Authentication**: Login required for all features
- **Input Validation**: Form validation on all inputs

## Technologies Used

### Backend
- **Django 6.0**: Web framework
- **SQLite**: Database (development)
- **Python 3.14**: Programming language

### Frontend
- **Bootstrap 5**: UI framework
- **Chart.js**: Data visualization
- **Bootstrap Icons**: Icon library
- **JavaScript**: Interactive features

### Development Tools
- **django-crispy-forms**: Form styling
- **crispy-bootstrap5**: Bootstrap integration

## Admin Panel

Access the Django admin panel at `http://127.0.0.1:8000/admin/` to:
- Manage users and habits
- View system statistics
- Debug data issues

## Contributing

1. Follow Django best practices
2. Maintain code quality and documentation
3. Test new features thoroughly
4. Use meaningful commit messages

## License

This project is for educational purposes. Feel free to modify and use as needed.

## Support

For issues or questions:
1. Check the Django documentation
2. Review the code comments
3. Test with different data scenarios
4. Ensure all dependencies are installed correctly
