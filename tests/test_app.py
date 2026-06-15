"""Tests for the FastAPI activities application using AAA pattern."""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    """Provide a test client for the FastAPI app."""
    return TestClient(app)


class TestGetActivities:
    """Tests for the GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """Arrange: Setup test client
        Act: Fetch all activities
        Assert: Verify response contains expected activities
        """
        # Arrange
        expected_activities = [
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Soccer Club",
            "Art Club",
            "Drama Club",
            "Math Olympiad",
            "Science Research Group"
        ]

        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) == 9
        for activity_name in expected_activities:
            assert activity_name in activities
            assert "description" in activities[activity_name]
            assert "schedule" in activities[activity_name]
            assert "max_participants" in activities[activity_name]
            assert "participants" in activities[activity_name]

    def test_get_activities_participant_structure(self, client):
        """Arrange: Setup test client
        Act: Fetch activities
        Assert: Verify participants are a list
        """
        # Arrange & Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        for activity_name, details in activities.items():
            assert isinstance(details["participants"], list)
            for participant in details["participants"]:
                assert isinstance(participant, str)
                assert "@" in participant  # Email format check


class TestSignupForActivity:
    """Tests for the POST /activities/{activity_name}/signup endpoint."""

    def test_signup_student_successfully(self, client):
        """Arrange: Prepare a new student email and activity name
        Act: Sign up the student for the activity
        Assert: Verify successful signup response
        """
        # Arrange
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"
        initial_response = client.get("/activities")
        initial_count = len(initial_response.json()[activity_name]["participants"])

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert email in result["message"]
        assert activity_name in result["message"]

        # Verify the participant was added
        check_response = client.get("/activities")
        new_count = len(check_response.json()[activity_name]["participants"])
        assert new_count == initial_count + 1
        assert email in check_response.json()[activity_name]["participants"]

    def test_signup_duplicate_student_fails(self, client):
        """Arrange: Set up existing participant
        Act: Try to sign up the same student again
        Assert: Verify 400 error with appropriate message
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already signed up

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 400
        result = response.json()
        assert "already signed up" in result["detail"].lower()

    def test_signup_nonexistent_activity_fails(self, client):
        """Arrange: Prepare a non-existent activity name
        Act: Try to sign up for the non-existent activity
        Assert: Verify 404 error
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()


class TestRemoveParticipant:
    """Tests for the DELETE /activities/{activity_name}/participants endpoint."""

    def test_remove_participant_successfully(self, client):
        """Arrange: Add a participant, then prepare to remove them
        Act: Delete the participant from an activity
        Assert: Verify successful removal
        """
        # Arrange
        activity_name = "Programming Class"
        email = "testremove@mergington.edu"

        # First, sign up the participant
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        verify_signup = client.get("/activities")
        assert email in verify_signup.json()[activity_name]["participants"]

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert email in result["message"]

        # Verify the participant was removed
        check_response = client.get("/activities")
        assert email not in check_response.json()[activity_name]["participants"]

    def test_remove_nonexistent_participant_fails(self, client):
        """Arrange: Prepare an email that's not in the activity
        Act: Try to delete a non-existent participant
        Assert: Verify 404 error
        """
        # Arrange
        activity_name = "Art Club"
        email = "nonexistent@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()

    def test_remove_from_nonexistent_activity_fails(self, client):
        """Arrange: Prepare a non-existent activity name
        Act: Try to delete a participant from non-existent activity
        Assert: Verify 404 error
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()
