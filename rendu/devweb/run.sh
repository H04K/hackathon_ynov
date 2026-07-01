#!/usr/bin/env bash
# Lancement en une commande (Linux/macOS) :  bash run.sh
set -e
pip install -r requirements.txt
python -m streamlit run app.py
