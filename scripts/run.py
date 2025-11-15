#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launcher script for PhotoTwin Application

Usage:
    python scripts/run.py
    # or from project root:
    python -m src.main
"""

import sys
import os

# Add parent directory to path to allow importing src module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    from src.main import main
    main()