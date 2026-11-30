import unittest

from app import create_app


class TestWarehouseApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_create_and_list_multiple_locations(self):
        self.client.post(
            "/locations", data={"name": "Cold room", "capacity": "20"}
        )
        response = self.client.post(
            "/locations", data={"name": "Shelf", "capacity": "10"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cold room", response.data)
        self.assertIn(b"Shelf", response.data)
        self.assertIn(b"Stock: 0 / 20.0", response.data)

    def test_add_and_remove_stock(self):
        self.client.post(
            "/locations", data={"name": "Cold room", "capacity": "10"}
        )

        self.client.post("/locations/1/add", data={"amount": "8"})
        response = self.client.post("/locations/1/remove", data={"amount": "3"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Stock: 5.0 / 10.0", response.data)

    def test_add_respects_capacity_and_remove_reports_available_stock(self):
        self.client.post("/locations", data={"name": "Shelf", "capacity": "5"})

        self.client.post("/locations/1/add", data={"amount": "8"})
        response = self.client.post("/locations/1/remove", data={"amount": "8"})

        self.assertIn(b"Removed 5 units.", response.data)
        self.assertIn(b"Stock: 0.0 / 5.0", response.data)

    def test_invalid_location_or_amount_is_rejected(self):
        self.client.post("/locations", data={"name": "Shelf", "capacity": "5"})

        invalid_amount = self.client.post(
            "/locations/1/add", data={"amount": "nan"}
        )
        missing_location = self.client.post(
            "/locations/2/add", data={"amount": "1"}
        )

        self.assertEqual(invalid_amount.status_code, 400)
        self.assertEqual(missing_location.status_code, 404)


if __name__ == "__main__":
    unittest.main()
