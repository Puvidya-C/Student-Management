# Northstar Student Reports

A Django-based student report management dashboard with SQLite storage, subject-level marks, automatic grades and pass/fail results, report search, and downloadable PDF report cards.

## Run locally

1. Install Python 3.10 or later.
2. Install the project dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Apply migrations (the initial migration creates a handful of sample student records):

   ```powershell
   python manage.py migrate
   ```

4. Start the development server:

   ```powershell
   python manage.py runserver
   ```

5. Open <http://127.0.0.1:8000/>.

Student data can also be managed at `/admin/` after creating an administrator with `python manage.py createsuperuser`.

Grades use the overall percentage: A+ (90+), A (80+), B (70+), C (60+), D (50+), and F (below 50). A student passes with an overall percentage of at least 40% and at least 35% in every subject.
