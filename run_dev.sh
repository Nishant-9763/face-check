#!/bin/bash
export PYTHONPATH=app
python -m uvicorn app.main:app --reload
