PYTHON ?= python3
decode.so: decode.cpp
	$(CXX) -O3 -std=c++17 -shared -fPIC decode.cpp -o decode.so

.PHONY: test run report pdf
test: decode.so
	$(PYTHON) test_decode.py

run: test
	shasum -a 256 -c models.sha256
	$(PYTHON) experiment.py
	$(MAKE) report

report:
	$(PYTHON) report.py > metrics.txt
	$(PYTHON) demo.py

pdf:
	tectonic article.tex
