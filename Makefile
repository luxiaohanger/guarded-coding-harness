.PHONY: test demo web

test:
	PYTHONPATH=src python3 -m unittest discover -s tests

demo:
	PYTHONPATH=src python3 -m guarded_harness.cli demo --workspace examples/demo_workspace

web:
	PYTHONPATH=src python3 -m guarded_harness.web --host 0.0.0.0 --port 8000
