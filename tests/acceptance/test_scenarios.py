import pytest
from django.urls import reverse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def test_admin_login_and_role_activation_controls(
    selenium_driver, live_server, admin_user, director_user
):
    driver = selenium_driver
    driver.get(live_server.url + '/login/')
    driver.find_element(By.NAME, 'correo').send_keys('admin_test@example.com')
    driver.find_element(By.NAME, 'password').send_keys('admin123')
    driver.find_element(By.CSS_SELECTOR, '#loginForm button[type="submit"]').click()
    WebDriverWait(driver, 5).until(EC.url_contains('/dashboard/'))

    driver.get(f"{live_server.url}{reverse('usuarios:rol_list')}")
    rows = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, 'tbody'))
    )

    assert director_user.id_rol.nombre_rol in rows.text
    assert rows.find_elements(By.CSS_SELECTOR, 'form button[type="submit"]')
    assert '/nuevo/' not in rows.get_attribute('innerHTML')
    assert 'fa-edit' not in rows.get_attribute('innerHTML')
    assert 'fa-trash' not in rows.get_attribute('innerHTML')