#!/usr/bin/env python
"""Script personalizado para ejecutar el servidor de desarrollo de Django."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    from django.core.management import execute_from_command_line
    if len(sys.argv) == 1:
        sys.argv = ['manage.py', 'runserver']
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()