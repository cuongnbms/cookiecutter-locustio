from locust import HttpUser, between, task

from tasks.example_task import create_item, delete_item, get_item


class LoadTestUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def create_and_get_flow(self):
        resp = create_item(self.client)
        if resp.status_code == 201:
            item_id = resp.json()["id"]
            get_item(self.client, item_id)

    @task(1)
    def full_lifecycle(self):
        resp = create_item(self.client)
        if resp.status_code == 201:
            item_id = resp.json()["id"]
            get_item(self.client, item_id)
            delete_item(self.client, item_id)
