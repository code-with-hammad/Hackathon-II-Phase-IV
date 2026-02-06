#!/usr/bin/env python3
"""
Test script to verify database connection and check if tasks are being stored
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db import engine
from models import Task, User, create_db_and_tables
from sqlmodel import Session, select
from datetime import datetime

def test_database_connection():
    print("Testing database connection...")

    try:
        # Try to create tables (this will test the connection)
        create_db_and_tables()
        print("[SUCCESS] Database connection successful")

        # Test creating a session and querying
        with Session(engine) as session:
            # Try to get all tasks (this shouldn't fail if connection works)
            statement = select(Task)
            tasks = session.exec(statement).all()
            print(f"[SUCCESS] Successfully connected to database. Found {len(tasks)} existing tasks")

            # Try to get all users
            user_statement = select(User)
            users = session.exec(user_statement).all()
            print(f"[SUCCESS] Found {len(users)} existing users")

            # Try creating a test task
            test_task = Task(
                user_id="test_user_123",
                title="Test Task",
                description="This is a test task to verify database functionality",
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )

            session.add(test_task)
            session.commit()
            session.refresh(test_task)

            print(f"[SUCCESS] Successfully created test task with ID: {test_task.id}")

            # Query the test task back
            retrieved_task = session.get(Task, test_task.id)
            if retrieved_task:
                print(f"[SUCCESS] Successfully retrieved test task: {retrieved_task.title}")

            # Try creating a test user
            test_user = User(
                email="test@example.com",
                name="Test User",
                hashed_password=User.hash_password("testpassword")
            )

            session.add(test_user)
            session.commit()
            session.refresh(test_user)

            print(f"[SUCCESS] Successfully created test user with ID: {test_user.id}")

            # Query the test user back
            retrieved_user = session.get(User, test_user.id)
            if retrieved_user:
                print(f"[SUCCESS] Successfully retrieved test user: {retrieved_user.email}")

            # Clean up test user
            session.delete(retrieved_user)
            session.commit()
            print("[SUCCESS] Test user cleaned up successfully")

            # Clean up test task
            session.delete(retrieved_task)
            session.commit()
            print("[SUCCESS] Test task cleaned up successfully")

        print("\n[SUCCESS] All database tests passed!")
        return True

    except Exception as e:
        print(f"[ERROR] Database connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    test_database_connection()