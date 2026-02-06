#!/usr/bin/env python3
"""
Integration test to verify the full user signup/login and task management flow
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import uuid
from db import engine
from models import User, Task, create_db_and_tables
from sqlmodel import Session, select
from datetime import datetime

def test_full_integration():
    print("Testing full integration: signup, login, task management...")

    try:
        # Create tables
        create_db_and_tables()

        with Session(engine) as session:
            # Step 1: Create a new user (simulate signup)
            test_email = f"integration_test_{uuid.uuid4()}@example.com"
            test_password = "secure_password_123"

            new_user = User(
                id=str(uuid.uuid4()),  # Generate a unique ID
                email=test_email,
                name="Integration Test User",
                hashed_password=User.hash_password(test_password)
            )

            session.add(new_user)
            session.commit()
            session.refresh(new_user)

            print(f"[SUCCESS] Created user with ID: {new_user.id}, email: {new_user.email}")

            # Step 2: Verify user can be retrieved and password verified
            retrieved_user = session.get(User, new_user.id)
            if retrieved_user and retrieved_user.verify_password(test_password):
                print("[SUCCESS] User authentication works correctly")
            else:
                print("[ERROR] User authentication failed")
                return False

            # Step 3: Create a task for this user
            test_task = Task(
                user_id=new_user.id,  # Use the user's ID as string
                title="Integration Test Task",
                description="Created during integration test",
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )

            session.add(test_task)
            session.commit()
            session.refresh(test_task)

            print(f"[SUCCESS] Created task with ID: {test_task.id} for user: {test_task.user_id}")

            # Step 4: Verify the task can be retrieved for this user
            user_tasks = session.exec(select(Task).where(Task.user_id == new_user.id)).all()
            if len(user_tasks) >= 1 and any(t.id == test_task.id for t in user_tasks):
                print(f"[SUCCESS] Retrieved {len(user_tasks)} tasks for user, including test task")
            else:
                print("[ERROR] Could not retrieve tasks for user")
                return False

            # Step 5: Update the task
            test_task.title = "Updated Integration Test Task"
            test_task.completed = True
            test_task.updated_at = datetime.utcnow()
            session.add(test_task)
            session.commit()

            # Verify update worked
            updated_task = session.get(Task, test_task.id)
            if updated_task and updated_task.title == "Updated Integration Test Task" and updated_task.completed:
                print("[SUCCESS] Task update worked correctly")
            else:
                print("[ERROR] Task update failed")
                return False

            # Step 6: Clean up test data
            session.delete(test_task)
            session.delete(retrieved_user)
            session.commit()

            print("[SUCCESS] All integration tests passed!")
            return True

    except Exception as e:
        print(f"[ERROR] Integration test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_full_integration()
    if success:
        print("\n🎉 Full integration test PASSED! Users and tasks are properly stored in NeonDB.")
    else:
        print("\n❌ Full integration test FAILED!")
        sys.exit(1)