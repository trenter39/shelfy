# Shelfy

Shelfy is a Django web application for browsing products and letting users list and manage their own products.

## Installation

Run these commands from the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py runserver
```

Open the local address printed by Django, usually `http://127.0.0.1:8000/`.

![shelfy preview](./preview.png)
