.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara666 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara666 demo

grafico:
	./bin/ara666 grafico assets/grafico.svg

serve:
	./bin/ara666 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara666 grafico /tmp/ara666-grafico-check.svg
	diff assets/grafico.svg /tmp/ara666-grafico-check.svg
	./bin/ara666 demo > /dev/null
	./bin/ara666 analisar exemplo/conversas.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
