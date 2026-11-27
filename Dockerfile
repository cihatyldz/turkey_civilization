# Siteyi (app/) ve veri hattını (src/turkciv) tek imajda taşır.
# app/data içindeki JSON'lar depoda hazır geldiği için imaj ağ erişimi olmadan da siteyi sunar.
# Veriyi imaj içinde yeniden üretmek için: docker build --build-arg REBUILD_DATA=1 -t turkciv .

FROM python:3.12-slim

WORKDIR /srv/turkciv
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TURKCIV_PORT=8080

COPY requirements.txt setup.py README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

COPY config ./config
COPY query ./query
COPY app ./app

ARG REBUILD_DATA=0
RUN if [ "$REBUILD_DATA" = "1" ]; then turkciv build; fi

EXPOSE 8080
CMD ["turkciv", "serve", "--host", "0.0.0.0"]
