# StudentManagementClient (browser client)
Django project that only serves templates + static CSS/JS. **No models, no database** (`DATABASES = {}`).
All data comes from the API through the JavaScript **Fetch API** (`portal/static/js/api.js`).

```bash
pip install -r requirements.txt
python manage.py runserver 8001      # start the backend on :8000 first
```
Configure the API URL with `API_BASE_URL` in `.env` (default `http://127.0.0.1:8000/api`). See the root `README.md`.
