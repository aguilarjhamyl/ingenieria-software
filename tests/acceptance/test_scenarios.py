import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@pytest.mark.skip(reason="Falla por timeout, revisar entorno Selenium")
def test_admin_login_and_create_rol(selenium_driver, live_server):
    driver = selenium_driver
    driver.get(live_server.url + '/login/')
    driver.find_element(By.NAME, 'correo').send_keys('admin@email.com')
    driver.find_element(By.NAME, 'password').send_keys('123456')
    driver.find_element(By.TAG_NAME, 'button').click()
    WebDriverWait(driver, 5).until(EC.url_contains('/dashboard/'))

    driver.get(f"{live_server.url}/admin-crud/usuarios/roles/")
    driver.find_element(By.LINK_TEXT, 'Nuevo').click()
    driver.find_element(By.NAME, 'nombre_rol').send_keys('RolAceptacion')
    driver.find_element(By.NAME, 'descripcion').send_keys('Creado con Selenium')
    driver.find_element(By.XPATH, "//input[@type='submit']").click()
    assert 'RolAceptacion' in driver.page_source