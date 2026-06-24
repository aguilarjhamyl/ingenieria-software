import os
import sys
import django

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.db import connection

def main():
    with connection.cursor() as cursor:
        cursor.execute("DROP TRIGGER IF EXISTS trigger_calcular_riesgo_reporte ON reporte_incidente_escolar;")
        cursor.execute("""
            CREATE TRIGGER trigger_calcular_riesgo_reporte
            BEFORE INSERT ON reporte_incidente_escolar
            FOR EACH ROW
            EXECUTE FUNCTION calcular_nivel_riesgo_reporte();
        """)
        print("Trigger actualizado a BEFORE INSERT correctamente.")

if __name__ == "__main__":
    main()