.PHONY: all test serve
all:            ## rebuild charts, findings.json and app/data.json from the CSVs in data/
	cd analysis && python outputs.py
test:           ## check the headline numbers
	python -m pytest -q tests
serve:          ## preview the app at http://localhost:8000
	cd app && python -m http.server 8000
