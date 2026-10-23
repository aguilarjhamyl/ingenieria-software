# Sistema Web de Detección y Gestión Temprana de Riesgo Psicoemocional en Estudiantes

**Caso de estudio: Unidad Educativa Patacamaya de Convenio**

![Estado del proyecto](https://img.shields.io/badge/Estado-En%20desarrollo-blue)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Framework-Django-092E20?logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Base%20de%20datos-PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Licencia](https://img.shields.io/badge/Uso-Acad%C3%A9mico-lightgrey)

## 1. Información general

| Campo | Descripción |
|---|---|
| Nombre del proyecto | Sistema Web de Detección y Gestión Temprana de Riesgo Psicoemocional en Estudiantes |
| Institución beneficiaria | Unidad Educativa Patacamaya de Convenio |
| Estudiante | Jhamyl Sergio Aguilar Tambo |
| Universidad | Universidad Privada Franz Tamayo (UNIFRANZ) |
| Carrera | Ingeniería de Sistemas |
| Asignatura | Proyecto Integrador Intermedio II |
| Docente | Lic. Patricia Fernández Quisbert |
| Gestión académica | 2026 |
| Versión documental | 1.0 |
| Estado | En desarrollo |

## 2. Descripción del proyecto

El proyecto consiste en el desarrollo de un sistema web orientado a apoyar la detección temprana, el registro, la clasificación y la gestión de situaciones de riesgo psicoemocional en estudiantes de la Unidad Educativa Patacamaya de Convenio.

La plataforma busca contribuir a la identificación oportuna de situaciones relacionadas con el acoso escolar (*bullying*), la violencia psicológica, la discriminación y otras dificultades emocionales que pueden afectar el bienestar y la convivencia escolar.

Para ello, se plantea una solución que centraliza los reportes estudiantiles en una base de datos y proporciona herramientas de administración y análisis que faciliten la revisión de los casos por parte de las autoridades autorizadas.

El sistema contempla la incorporación de técnicas de inteligencia artificial, procesamiento de lenguaje natural y visión artificial como mecanismos de apoyo para identificar posibles indicadores de riesgo.

**Importante:** la clasificación automatizada constituye una herramienta de apoyo y no un diagnóstico psicológico. Los casos deben ser revisados por personal autorizado, especialmente cuando presentan indicadores de riesgo elevado.

## 3. Problemática identificada

En el entorno educativo pueden presentarse situaciones de acoso escolar, discriminación, violencia psicológica y malestar emocional que no siempre son comunicadas oportunamente a las autoridades.

Entre los principales problemas que motivan el proyecto se encuentran:

- Dificultad para comunicar situaciones de acoso por temor a represalias.
- Registro disperso o insuficiente de incidentes escolares.
- Demoras en la identificación y revisión de casos que requieren atención.
- Limitaciones para organizar y consultar los reportes recibidos.
- Necesidad de contar con información estructurada para apoyar la toma de decisiones.
- Falta de herramientas centralizadas para realizar el seguimiento de los incidentes.

La propuesta busca ofrecer un canal de comunicación accesible y una herramienta de gestión que facilite el registro, la consulta y la futura atención sistemática de los casos.

## 4. Objetivos del proyecto

### 4.1. Objetivo general

Desarrollar un sistema web para la detección y gestión temprana de situaciones de riesgo psicoemocional en estudiantes de la Unidad Educativa Patacamaya de Convenio, mediante el registro estructurado de reportes y la incorporación progresiva de herramientas de análisis automatizado que apoyen la identificación y atención oportuna de posibles casos de riesgo.

### 4.2. Objetivos específicos

- Implementar un formulario web para el registro de situaciones de acoso escolar y problemas emocionales.
- Centralizar los reportes en una base de datos relacional.
- Proporcionar una interfaz de administración para consultar y revisar los reportes.
- Gestionar el acceso mediante cuentas y roles autorizados.
- Incorporar progresivamente mecanismos de clasificación de riesgo mediante análisis de texto.
- Desarrollar alertas para facilitar la identificación de reportes prioritarios.
- Integrar herramientas de apoyo emocional y análisis de expresiones faciales, según el alcance técnico definido.
- Planificar e implementar módulos de seguimiento y estadísticas para futuras iteraciones.
- Aplicar buenas prácticas de seguridad, privacidad y organización del código fuente.

## 5. Alcance del sistema

El sistema contempla los siguientes componentes:

1. **Registro de reportes:** recepción de información sobre posibles situaciones de acoso o malestar emocional.
2. **Administración de usuarios:** gestión del acceso al sistema para personal autorizado.
3. **Consulta de reportes:** visualización de los incidentes registrados y acceso a sus detalles.
4. **Clasificación de riesgo:** análisis automatizado en desarrollo para identificar indicadores presentes en los reportes.
5. **Alertas de riesgo:** notificación visual de los casos que requieren revisión prioritaria.
6. **Chatbot de apoyo emocional:** orientación inicial mediante respuestas automatizadas.
7. **Análisis facial:** módulo complementario en desarrollo para explorar expresiones faciales.
8. **Seguimiento de casos:** módulo previsto para registrar acciones y cambios de estado.
9. **Estadísticas:** módulo previsto para resumir la información y visualizar tendencias institucionales.

El alcance se encuentra sujeto al avance de la implementación. La presencia de un módulo en esta descripción no significa que todas sus funciones estén terminadas.

## 6. Tecnologías utilizadas

Las siguientes tecnologías forman parte del stack técnico descrito para el proyecto. Su utilización efectiva debe verificarse en las dependencias y el código fuente del repositorio.

### 6.1. Backend

- **Python:** lenguaje principal para la lógica de la aplicación.
- **Django:** framework web para estructurar el sistema, gestionar las vistas, las rutas, los modelos y la administración.
- **Django REST Framework:** herramienta prevista para la construcción de servicios API cuando corresponda.

### 6.2. Frontend

- **HTML5:** estructura de las páginas.
- **CSS3:** estilos y presentación de la interfaz.
- **JavaScript:** interactividad del lado del cliente.
- **Bootstrap 5:** componentes y recursos para interfaces adaptables, si está integrado en la versión actual.

### 6.3. Base de datos

- **PostgreSQL:** sistema de gestión de bases de datos relacional destinado al almacenamiento de usuarios, reportes, alertas y registros asociados.

### 6.4. Herramientas de análisis e inteligencia artificial

Según la arquitectura planteada, se consideran las siguientes tecnologías:

| Tecnología | Aplicación prevista |
|---|---|
| scikit-learn | Modelos de aprendizaje automático y clasificación |
| spaCy | Procesamiento de lenguaje natural |
| NLTK | Procesamiento y análisis de texto |
| OpenCV | Procesamiento de imágenes y visión artificial |
| TensorFlow | Desarrollo o ejecución de modelos de aprendizaje automático |
| Pandas | Manipulación y análisis de datos |
| NumPy | Operaciones numéricas |
| Rasa | Desarrollo de asistentes conversacionales |
| Hugging Face Transformers | Exploración de modelos de lenguaje preentrenados |

La inclusión de estas herramientas en la arquitectura no implica que todas estén instaladas o integradas en la versión actual.

### 6.5. Herramientas de desarrollo y gestión

- **Visual Studio Code:** entorno de desarrollo.
- **Git:** control de versiones.
- **GitHub:** almacenamiento y publicación del código fuente.
- **Asana:** organización del cronograma de actividades.
- **Jira:** planificación y seguimiento de tareas.
- **Postman:** pruebas de API, cuando existan endpoints disponibles.

## 7. Arquitectura general

La solución se organiza conceptualmente en tres capas principales.

```text
┌──────────────────────────────────────────┐
│          CAPA DE PRESENTACIÓN             │
│         HTML · CSS · JavaScript            │
│ Formulario público y panel administrativo  │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          CAPA DE APLICACIÓN               │
│                 Django                    │
│ Usuarios · Reportes · Validaciones        │
│ Gestión · Alertas · Servicios             │
└──────────────┬───────────────┬───────────┘
               │               │
               ▼               ▼
┌──────────────────────┐ ┌─────────────────┐
│     PostgreSQL       │ │ Módulos de       │
│ Usuarios y reportes  │ │ análisis         │
│ Datos y seguimiento  │ │ NLP · IA · Visión│
└──────────────────────┘ └─────────────────┘
```

Este diagrama representa la arquitectura conceptual del proyecto. La conexión efectiva entre Django, PostgreSQL y los módulos de inteligencia artificial depende de la implementación disponible en el código.

## 8. Funcionalidades y estado de desarrollo

El estado de avance documentado para el proyecto es el siguiente:

| N.º | Módulo | Descripción | Estado |
|---:|---|---|---|
| 1 | Gestión de usuarios y acceso | Inicio de sesión y administración de usuarios con roles autorizados. | Completo |
| 2 | Registro de reportes | Formulario para comunicar situaciones de acoso o problemas emocionales. | Completo |
| 3 | Panel de visualización | Consulta de reportes recibidos y acceso a sus detalles. | Completo |
| 4 | Base de datos de reportes | Almacenamiento estructurado de los reportes en PostgreSQL. | Completo |
| 5 | Clasificación de riesgo mediante NLP | Análisis textual e identificación de indicadores de riesgo. | Parcial |
| 6 | Alertas automáticas | Identificación visual de reportes que requieren atención prioritaria. | Parcial |
| 7 | Chatbot de apoyo emocional | Respuestas automatizadas y orientación inicial. | Parcial |
| 8 | Detección de emociones mediante cámara | Análisis complementario de expresiones faciales. | Parcial |
| 9 | Seguimiento de casos | Registro de acciones, notas y estados de atención. | No implementado |
| 10 | Reportes y estadísticas | Gráficos y resúmenes sobre la incidencia de casos. | No implementado |

**Definición de estados:**

- **Completo:** funcionalidad indicada como terminada en el informe de avance.
- **Parcial:** existe un desarrollo inicial o prototipo, pero requiere completar o integrar componentes.
- **No implementado:** funcionalidad pendiente de desarrollo.

Estos estados deben actualizarse cuando se produzcan cambios importantes en el sistema.

## 9. Flujo general de funcionamiento

El flujo de trabajo previsto para el sistema es:

1. El estudiante accede al formulario de reportes.
2. Introduce la información solicitada sobre la situación que desea comunicar.
3. El sistema valida y registra los datos recibidos.
4. El reporte se almacena en la base de datos.
5. Los módulos automatizados disponibles pueden analizar el contenido y proponer una clasificación de riesgo.
6. El personal autorizado consulta los reportes y revisa las alertas disponibles.
7. Los casos que requieren atención se derivan al procedimiento institucional correspondiente.
8. En futuras versiones, el módulo de seguimiento permitirá registrar acciones y actualizar el estado de los casos.

Los pasos de análisis automatizado y seguimiento dependen de la disponibilidad real de los módulos correspondientes.

## 10. Requisitos previos

Para preparar un entorno local de desarrollo se consideran los siguientes requisitos:

- Python compatible con las dependencias instaladas en el proyecto.
- PostgreSQL instalado y en funcionamiento.
- Git instalado.
- Un editor de código, como Visual Studio Code.
- Un navegador web actualizado.
- Las dependencias Python definidas por el proyecto.
- Variables de configuración y credenciales de la base de datos.

Las versiones exactas deben confirmarse en los archivos de configuración y dependencias del repositorio.

## 11. Instalación y ejecución local

Los siguientes pasos son una guía para una aplicación Django convencional. Deben adaptarse si la estructura actual del repositorio utiliza otra configuración.

### 11.1. Clonar el repositorio

```bash
git clone https://github.com/aguilarjhamyl/ingenieria-software.git
cd ingenieria-software
```

### 11.2. Crear un entorno virtual

En Windows:

```bash
py -m venv .venv
.venv\Scripts\activate
```

En Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 11.3. Instalar las dependencias

Si el repositorio contiene un archivo `requirements.txt`:

```bash
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

Si el proyecto utiliza otro archivo de dependencias, sigue el procedimiento definido en ese archivo.

### 11.4. Configurar PostgreSQL

Crea una base de datos para el entorno local y configura la conexión con Django mediante las variables de entorno o el archivo de configuración que utilice el proyecto.

Ejemplo de variables de configuración:

```dotenv
DB_NAME=nombre_de_la_base
DB_USER=usuario_de_postgres
DB_PASSWORD=tu_contrasena_local
DB_HOST=localhost
DB_PORT=5432
```

Los nombres anteriores son ilustrativos. Deben coincidir con los que lea realmente la aplicación.

No publiques contraseñas reales, claves secretas ni credenciales en GitHub.

### 11.5. Aplicar las migraciones

Una vez configurada la base de datos y desde la carpeta que contiene `manage.py`, ejecuta:

```bash
py manage.py migrate
```

### 11.6. Crear un usuario administrador

```bash
py manage.py createsuperuser
```

Introduce los datos solicitados por Django.

### 11.7. Iniciar el servidor de desarrollo

```bash
py manage.py runserver
```

Si la configuración y las dependencias están completas, la aplicación estará disponible normalmente en:

`http://127.0.0.1:8000/`

La ruta exacta de acceso y las páginas disponibles dependen de las URLs configuradas en el proyecto.

## 12. Seguridad y protección de la información

Debido a que el sistema gestiona información relacionada con estudiantes y posibles situaciones sensibles, la seguridad debe considerarse un requisito fundamental.

Se plantean las siguientes medidas:

- Restringir el acceso al panel administrativo a usuarios autorizados.
- Validar los datos recibidos desde los formularios.
- Proteger las credenciales y las claves secretas mediante variables de entorno.
- Evitar almacenar contraseñas en texto plano; utilizar los mecanismos seguros de autenticación de Django.
- Limitar el acceso a los reportes según los permisos correspondientes.
- Evitar la publicación de información personal en repositorios, capturas o archivos de prueba.
- Utilizar datos anonimizados para las pruebas y el entrenamiento de modelos.
- Establecer políticas de conservación y eliminación de información.
- Revisar las implicaciones de privacidad antes de incorporar cámaras o procesamiento de imágenes.
- Mantener copias de seguridad y procedimientos de recuperación.

Las medidas anteriores constituyen recomendaciones de diseño y deben verificarse en la implementación real.

## 13. Limitaciones identificadas y mejoras propuestas

| Limitación | Mejora propuesta |
|---|---|
| El modelo de análisis textual puede depender de palabras clave y no interpretar correctamente ciertos contextos. | Evaluar modelos de NLP con datos representativos y anonimizados, midiendo falsos positivos y falsos negativos. |
| La detección facial puede verse afectada por la iluminación y la calidad de la cámara. | Mejorar el preprocesamiento, probar diferentes condiciones y permitir que el módulo sea opcional. |
| El chatbot dispone de respuestas limitadas. | Ampliar los diálogos, evaluar herramientas conversacionales y utilizar recursos de orientación validados. |
| No existe un módulo completo de seguimiento de casos. | Implementar notas, responsables, estados de atención e historial de acciones. |
| No se dispone de estadísticas consolidadas. | Desarrollar gráficos por nivel de riesgo, curso, tipo de incidente y periodo. |
| La disponibilidad depende de la infraestructura donde se ejecute el sistema. | Mejorar el monitoreo, las copias de seguridad y la estrategia de despliegue. |

La clasificación automática debe apoyar la revisión humana y no sustituir la valoración profesional ni los protocolos de protección escolar.

## 14. Gestión del proyecto

Para organizar el desarrollo y mantener evidencias verificables del avance académico, se utilizan las siguientes herramientas:

### Asana — Cronograma de actividades

Permite organizar las actividades, establecer fechas, definir responsables cuando corresponda y visualizar el cronograma del proyecto.

**Enlace:** [Abrir proyecto en Asana](https://app.asana.com/1/1190875799539250/project/1219802718003101/list/1219803005113928)

### Jira — Planificación y seguimiento

Permite registrar tareas, organizar el trabajo pendiente, dar seguimiento al desarrollo de módulos y controlar el progreso mediante un tablero.

**Enlace:** [Abrir proyecto en Jira](https://mi-proyecto-2026.atlassian.net/jira/software/projects/SCRUM/boards/1?filter=&groupBy=none&atlOrigin=eyJpIjoiYmIwOTVlNTdiM2I4NDJlZGIyZDc4YTllY2RkOTI3M2UiLCJwIjoiaiJ9)

### GitHub — Control de versiones

Permite almacenar el código fuente, mantener un historial de cambios mediante commits y facilitar la revisión del trabajo desarrollado.

**Enlace:** [Abrir repositorio de GitHub](https://github.com/aguilarjhamyl/ingenieria-software)

## 15. Estructura del repositorio

La estructura definitiva debe documentarse de acuerdo con las carpetas y archivos que existan realmente en el repositorio.

Una estructura orientativa para una aplicación Django podría ser:

```text
ingenieria-software/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── aplicaciones/
│   ├── usuarios/
│   ├── reportes/
│   ├── alertas/
│   └── seguimiento/
├── templates/
├── static/
└── tests/
```

Esta estructura es ilustrativa y no implica que todos esos directorios existan actualmente. No deben documentarse carpetas inexistentes como si ya formaran parte del sistema.

## 16. Pruebas y validación

Las siguientes actividades forman parte de la validación recomendada para el proyecto:

- Comprobar el acceso de usuarios autorizados.
- Verificar la validación de los campos del formulario.
- Confirmar que los reportes se guarden y puedan consultarse correctamente.
- Comprobar que los permisos impidan el acceso no autorizado.
- Probar los escenarios de clasificación de riesgo con datos de prueba.
- Verificar la generación y visualización de alertas.
- Evaluar el comportamiento del chatbot en diferentes situaciones.
- Probar el módulo de cámara en distintas condiciones, si está habilitado.
- Revisar los errores de conexión con PostgreSQL.
- Comprobar que la instalación pueda reproducirse en un entorno limpio.

Estas pruebas deben ejecutarse y documentarse antes de declarar los módulos como validados.

## 17. Contribución y control de versiones

Este repositorio corresponde a un proyecto académico individual.

Los cambios pueden organizarse mediante commits descriptivos que permitan identificar las modificaciones realizadas.

Ejemplos de mensajes de commit:

```text
feat: implementar registro de reportes escolares
feat: agregar panel de administración de reportes
fix: corregir validación del formulario
docs: ampliar documentación del proyecto
refactor: mejorar organización del código
```

Los ejemplos anteriores son propuestas de nomenclatura, no un historial de cambios ya realizado.

## 18. Privacidad y uso responsable

El sistema aborda situaciones potencialmente sensibles que involucran a estudiantes. Por ello:

- Los reportes deben ser tratados de forma confidencial.
- El acceso a la información debe limitarse a las personas autorizadas.
- Los resultados de los modelos automatizados deben revisarse antes de tomar decisiones.
- Las imágenes y los datos emocionales requieren especial cuidado y una justificación clara de su utilización.
- Los modelos no deben utilizarse para etiquetar definitivamente a un estudiante ni para emitir diagnósticos psicológicos.
- Las situaciones urgentes deben gestionarse mediante los protocolos institucionales y la intervención humana correspondiente.

## 19. Estado actual y trabajo futuro

De acuerdo con el avance documentado, el sistema cuenta con componentes funcionales para la administración de usuarios, el registro y la consulta de reportes y su almacenamiento en PostgreSQL.

Los módulos de clasificación de riesgo, alertas, chatbot y análisis facial se encuentran en desarrollo parcial. El seguimiento formal de casos y la generación de estadísticas se identifican como funcionalidades pendientes.

Las siguientes iteraciones deberían priorizar:

1. Consolidar la integración de los módulos existentes.
2. Validar la clasificación de riesgo con casos de prueba representativos.
3. Completar el flujo de alertas y revisión humana.
4. Desarrollar el seguimiento de casos.
5. Implementar estadísticas útiles para la gestión institucional.
6. Fortalecer las pruebas, la seguridad y la documentación técnica.

## 20. Autor

**Jhamyl Sergio Aguilar Tambo**

Estudiante de Ingeniería de Sistemas  
Universidad Privada Franz Tamayo (UNIFRANZ)  
El Alto – Bolivia  
Gestión académica 2026

## 21. Enlaces oficiales del proyecto

- **Repositorio de GitHub:** https://github.com/aguilarjhamyl/ingenieria-software
- **Planificación en Asana:** https://app.asana.com/1/1190875799539250/project/1219802718003101/list/1219803005113928
- **Planificación en Jira:** https://mi-proyecto-2026.atlassian.net/jira/software/projects/SCRUM/boards/1

---


*Documento de referencia del proyecto académico. La documentación debe mantenerse sincronizada con el código fuente y el estado real de las funcionalidades implementadas.*
