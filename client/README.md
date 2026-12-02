# Browser client

This folder contains the Django pages and static files used in the browser. It has no models and no database connection. All data is requested from the API using the JavaScript Fetch API.

```bash
pip install -r requirements.txt
python manage.py runserver 8001
```
Start the API first on port 8000, then open `http://127.0.0.1:8001/`. The API address can be changed with `API_BASE_URL` in `.env`.
