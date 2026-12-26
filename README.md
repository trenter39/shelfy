# Shelfy

Shelfy is a Django web application for browsing products and letting users list and manage their own products.

## Installation

Run these commands from the project directory:

```
py -m venv .venv
.\.venv\Scripts\Activate
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py collectstatic --noinput
py manage.py runserver
```

Open the local address printed by Django, usually `http://127.0.0.1:8000/`.

![shelfy preview](./preview.png)
