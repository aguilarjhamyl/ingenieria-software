from locust import HttpUser, task, between

class WebsiteUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.client.post("/login/", {
            "correo": "admin@email.com",
            "password": "123456"
        })

    @task(3)
    def view_dashboard(self):
        self.client.get("/dashboard/")

    @task(2)
    def view_reportes(self):
        self.client.get("/admin-crud/reportes/reportes/")

    @task(1)
    def create_reporte(self):
        self.client.get("/admin-crud/reportes/reportes/crear/")