FROM python:3.11-slim

WORKDIR /app

COPY ../src/drone_udp_server.py ./src/
COPY ../src/env_setup_loader.py ./src/
COPY ../src/config_data.py ./src/
COPY ../src/ground_station.py ./src/

COPY ../requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY ../config.json /app/config.json

CMD ["python", "src/ground_station.py"]
