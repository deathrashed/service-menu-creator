.PHONY: test check test-online

# Requires Python 3, PyQt6, CMake, a C++ compiler, Qt 6 and KF6 development files.
test:
	python3 tests/run_tests.py

check: test

test-online:
	SMC_TEST_NETWORK=1 python3 tests/run_tests.py
