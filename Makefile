# Sık kullanılan komutlar. Hepsi depo kök dizininden çalıştırılır.
PYTHON ?= python3
IL ?= bursa

.PHONY: yardim kur test lint duzelt tara tara-hepsi site

yardim: ## Komutları listeler
	@grep -E "^[a-z-]+:.*## " $(MAKEFILE_LIST) | awk -F ":.*## " '{printf "  %-12s %s\n", $$1, $$2}'

kur: ## Geliştirme bağımlılıklarını kurar
	$(PYTHON) -m pip install -r requirements-dev.txt

test: ## Testleri çalıştırır
	$(PYTHON) -m pytest -q

lint: ## Kod denetimi (ruff)
	$(PYTHON) -m ruff check .

duzelt: ## Otomatik düzeltilebilen denetim bulgularını düzeltir
	$(PYTHON) -m ruff check . --fix

tara: ## Tek il için deneme taraması (örn. make tara IL=ankara); sonuç .yerel-veri/ altına yazılır
	$(PYTHON) -m tarayici --veri-dizini .yerel-veri --il $(IL)

tara-hepsi: ## Tüm illerin deneme taraması; sonuç .yerel-veri/ altına yazılır
	$(PYTHON) -m tarayici --veri-dizini .yerel-veri

site: ## Siteyi yerelde açar: http://localhost:8000
	$(PYTHON) -m http.server -d docs 8000
