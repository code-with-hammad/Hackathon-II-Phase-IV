#!/usr/bin/env python3
"""
Script to check the current database schema
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db import engine
from sqlmodel import text

def check_schema():
    print("Checking database schema...")

    with engine.connect() as conn:
        # Check the columns in the user table
        result = conn.execute(text("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_name = 'user'
            ORDER BY ordinal_position;
        """))

        print("User table schema:")
        for row in result:
            print(f"  {row.column_name}: {row.data_type}, nullable: {row.is_nullable}, default: {row.column_default}")

        print()

        # Check the columns in the task table
        result = conn.execute(text("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_name = 'task'
            ORDER BY ordinal_position;
        """))

        print("Task table schema:")
        for row in result:
            print(f"  {row.column_name}: {row.data_type}, nullable: {row.is_nullable}, default: {row.column_default}")

if __name__ == "__main__":
    check_schema()