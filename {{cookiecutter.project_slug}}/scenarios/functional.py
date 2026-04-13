from locust import HttpUser, between, task

from tasks.example_task import create_item, delete_item, get_item


class FunctionalTestUser(HttpUser):
    wait_time = between(0, 0)

    @task
    def test_item_lifecycle(self):
        # Step 1: Create
        resp = create_item(self.client)
        assert resp.status_code == 201, f"Create failed: {resp.status_code}"
        item_id = resp.json()["id"]

        # Step 2: Get and verify
        resp = get_item(self.client, item_id)
        assert resp.status_code == 200, f"Get failed: {resp.status_code}"
        assert resp.json()["name"] == "test-item"

        # Step 3: Delete and verify
        resp = delete_item(self.client, item_id)
        assert resp.status_code == 204, f"Delete failed: {resp.status_code}"

        # Done — stop after one run
        self.environment.runner.quit()
