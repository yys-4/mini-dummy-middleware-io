FROM python:3.11-slim
ENV PIP_NO_CACHE_DIR=1
WORKDIR /app

# git is required by middleware-bootstrap during instrumentation install
RUN apt-get update \ 
	&& apt-get install -y --no-install-recommends git \ 
	&& rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && middleware-bootstrap -a install
COPY . .
EXPOSE 5000
CMD ["middleware-run", "python", "app.py"]
