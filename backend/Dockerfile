FROM python:3.12

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY backend/requirements.txt .

RUN uv venv /app/.venv && \
    uv pip install -r requirements.txt

RUN uv pip install "fastapi[standard]"

COPY backend/auto_admin_bot ./auto_admin_bot

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000
CMD ["fastapi", "run", "auto_admin_bot/main.py", "--port", "8000"]