#!/bin/bash
set -e

pip install -r requirements.txt -q
flask db upgrade
