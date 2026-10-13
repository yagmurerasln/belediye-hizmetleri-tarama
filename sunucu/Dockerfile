FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 TZ=Europe/Istanbul
WORKDIR /uygulama
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# docs/veri ve excel/ ilk açılışta /veri altına kopyalanır (tohum); sonraki güncellemeler orada tutulur.
COPY tarayici tarayici
COPY excel excel
COPY docs docs
ENV SITE_DIZINI=/uygulama/docs \
    VERI_DIZINI=/veri/site-verisi \
    EXCEL_DOSYA=/veri/excel/e-devlet-calismasi.xlsm \
    YEDEK_DIZINI=/veri/yedek
EXPOSE 8080
HEALTHCHECK --interval=60s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/durum')"
CMD ["python", "-m", "tarayici.servis"]
