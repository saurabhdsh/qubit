#!/bin/bash
# Quick script to run QuBit CLI

cd "$(dirname "$0")"
source venv/bin/activate
python -m cli.main start

