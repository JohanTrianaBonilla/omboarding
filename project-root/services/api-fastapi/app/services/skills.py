"""Catalogo de habilidades y su deteccion en el texto de una hoja de vida.

Para agregar una habilidad: escribirla en SKILLS como "Nombre" o "Nombre: variante, variante".
No importan mayusculas, tildes, ni si las palabras van separadas por espacio, guion o juntas
("power bi" tambien reconoce "PowerBI" y "power-bi").
Si el nombre es tambien una palabra comun (Go, Word, R), va en LIST_ONLY.
"""

import re
import unicodedata

SKILLS = {
    "Lenguajes": """
        Python
        Java
        JavaScript: js, java script, ecmascript, es6
        TypeScript
        C#: c sharp, csharp
        C++: cpp
        PHP
        Ruby
        Go: golang
        Rust
        Kotlin
        Swift: swiftui
        Scala
        Perl
        R: rstudio, r studio, lenguaje r
        MATLAB
        Dart
        Lua
        Haskell
        Elixir
        Clojure
        Groovy
        Objective-C
        Visual Basic: vb.net, vba, visual basic .net
        COBOL
        Delphi
        Fortran
        Assembly: ensamblador, assembler
        Solidity
        Bash: shell script, shell scripting, bash scripting
        PowerShell
        SQL
        PL/SQL: plsql
        T-SQL: transact sql
        ABAP
        Apex: salesforce apex
    """,
    "Frontend": """
        HTML: html5
        CSS: css3
        Sass: scss
        React: react.js, react js
        Next.js: next js
        Angular: angular.js, angular js
        Vue.js: vue, vue js
        Nuxt: nuxt.js, nuxt js
        Svelte: sveltekit
        jQuery
        Redux
        Bootstrap
        Tailwind CSS: tailwind
        Material UI: mui
        Vite
        Webpack
        Three.js: threejs
        D3.js: d3js
        WordPress
        Elementor
        Shopify
        WooCommerce
        Drupal
        Joomla
        Magento
        Webflow
    """,
    "Backend": """
        Node.js: node, node js
        Express: express.js, express js
        NestJS: nest.js
        FastAPI
        Django: django rest framework
        Flask
        SQLAlchemy
        Spring Boot: spring framework, spring mvc
        Hibernate
        Jakarta EE: java ee, j2ee
        .NET: .net core, .net framework, dotnet
        ASP.NET: asp.net core, asp.net mvc
        Entity Framework
        Laravel
        Symfony
        CodeIgniter
        Ruby on Rails: rails
        APIs REST: api rest, rest api, rest apis, restful, api restful, apis restful, servicios rest
        GraphQL
        gRPC
        SOAP
        WebSockets: websocket
        Microservicios: microservices, microservicio
        RabbitMQ
        Apache Kafka: kafka
        Celery
        Nginx
        Apache Tomcat: tomcat
    """,
    "Movil y videojuegos": """
        Android: android studio
        iOS
        Flutter
        React Native
        Ionic
        Xamarin
        .NET MAUI
        Jetpack Compose
        Unity: unity3d, unity 3d
        Unreal Engine
        Godot
    """,
    "Bases de datos": """
        PostgreSQL: postgres
        MySQL
        MariaDB
        SQL Server: mssql, microsoft sql server, ms sql server, ms sql
        Oracle: oracle database
        SQLite
        MongoDB: mongo
        Redis
        Cassandra
        DynamoDB
        Firebase: firestore
        Supabase
        Elasticsearch
        Neo4j
        Qdrant
        Pinecone
        Microsoft Access: ms access
        NoSQL
    """,
    "Nube y DevOps": """
        AWS: amazon web services
        AWS Lambda
        Azure: microsoft azure
        Azure DevOps
        Google Cloud: gcp, google cloud platform
        Heroku
        Vercel
        Netlify
        DigitalOcean
        Docker: docker compose, dockerfile
        Kubernetes: k8s
        OpenShift
        Helm
        Terraform
        Ansible
        Puppet
        Jenkins
        GitHub Actions
        GitLab CI: gitlab ci/cd
        CI/CD: integracion continua
        DevOps
        Prometheus
        Grafana
        Datadog
        Splunk
        Linux: ubuntu, debian, red hat, centos
        Unix
        Windows Server
        Active Directory: directorio activo
        VMware
        Git
        GitHub
        GitLab
        Bitbucket
    """,
    "Datos e inteligencia artificial": """
        Machine Learning: aprendizaje automatico
        Deep Learning: aprendizaje profundo
        Inteligencia artificial: artificial intelligence
        NLP: procesamiento de lenguaje natural, natural language processing
        Computer Vision: vision por computador, vision artificial
        LLM: llms, large language models
        IA generativa: generative ai
        Prompt Engineering
        RAG
        OpenAI: chatgpt
        LangChain
        Hugging Face
        TensorFlow
        PyTorch
        Keras
        scikit-learn: sklearn
        OpenCV
        Pandas
        NumPy
        Matplotlib
        Jupyter: jupyter notebook
        Apache Spark: pyspark
        Hadoop
        Databricks
        Snowflake
        BigQuery
        Redshift
        Airflow: apache airflow
        dbt
        ETL
        Big Data
        Data Warehouse: bodega de datos
        Ciencia de datos: data science
        Analisis de datos: data analysis, data analytics, analitica de datos
        Estadistica: statistics
        Power BI
        Power Query
        DAX
        Tableau
        Looker Studio: looker, google data studio
        Qlik: qlikview, qlik sense
        SPSS
        Stata
    """,
    "Pruebas y seguridad": """
        Pruebas de software: software testing, qa testing, control de calidad de software
        Pruebas automatizadas: test automation, automatizacion de pruebas
        Pruebas unitarias: unit testing, unit tests
        Selenium
        Cypress
        Playwright
        Jest
        JUnit
        Pytest
        Postman
        JMeter
        Cucumber
        SonarQube
        Ciberseguridad: cybersecurity, seguridad informatica
        Hacking etico: ethical hacking, pentesting
        ISO 27001
        OWASP
        Firewall: firewalls
        Redes: redes de computadores, networking, tcp/ip
        CCNA
        Cisco
        Soporte tecnico: technical support, mesa de ayuda, help desk
        Mantenimiento de computadores: mantenimiento de equipos de computo
    """,
    "Diseno y multimedia": """
        Figma
        Adobe XD
        Photoshop
        Illustrator
        InDesign
        After Effects
        Premiere Pro: adobe premiere
        Canva
        CorelDRAW: corel draw
        Blender
        DaVinci Resolve
        UX/UI: ui/ux, ux, ui
        Diseno grafico: graphic design
        Edicion de video: video editing
        Fotografia
        AutoCAD
        Revit
        SketchUp
        SolidWorks
        Civil 3D
        ArcGIS
    """,
    "Gestion y metodologias": """
        Scrum
        Kanban
        Metodologias agiles: agile, metodologia agil
        PMBOK: pmp
        ITIL
        Lean
        Six Sigma
        Jira
        Confluence
        Trello
        Asana
        Microsoft Project: ms project
        Gestion de proyectos: project management, gerencia de proyectos
        Business Intelligence: inteligencia de negocios
        ISO 9001
        BPMN
        UML
    """,
    "Ofimatica y negocio": """
        Excel: excel avanzado
        Microsoft Word: ms word
        PowerPoint
        Microsoft Office: ms office, office 365, microsoft 365, paquete office
        Google Workspace: g suite, google sheets
        SharePoint
        Power Automate
        Power Apps
        SAP
        ERP
        CRM
        Salesforce
        HubSpot
        Zoho
        Odoo
        Oracle NetSuite: netsuite
        Siigo
        World Office
        Helisa
        Contabilidad: accounting
        Facturacion: facturacion electronica
        Nomina: payroll
        Auditoria
        NIIF: ifrs
        Finanzas: analisis financiero
        Tesoreria
        Cartera: gestion de cartera
        Recursos humanos: talento humano, human resources
        Reclutamiento: seleccion de personal, recruiting
        Seguridad y salud en el trabajo: sg-sst, sst
        Ventas
        Atencion al cliente: servicio al cliente, customer service
        Call center: contact center
        Marketing digital: digital marketing
        SEO
        SEM
        Google Ads
        Google Analytics
        Meta Ads: facebook ads
        Community Manager: gestion de redes sociales
        Comercio electronico: e-commerce
        Logistica: logistics
        Inventarios: control de inventarios, inventario
        Cadena de suministro: supply chain
        Compras: procurement
    """,
    "Habilidades personales": """
        Liderazgo: leadership
        Trabajo en equipo: teamwork
        Comunicacion asertiva: comunicacion efectiva, habilidades de comunicacion, communication skills
        Resolucion de problemas: solucion de problemas, problem solving
        Pensamiento critico: critical thinking
        Gestion del tiempo: manejo del tiempo, time management
        Adaptabilidad
        Creatividad
        Negociacion
        Trabajo bajo presion
    """,
    "Idiomas": """
        Ingles: english
        Frances: french
        Portugues: portuguese
        Aleman: german
        Italiano: italian
        Mandarin: chino mandarin
    """,
}

# Nombres que se guardan con tilde o enie; arriba van sin ellas
ACCENTED = {
    "Analisis de datos": "Análisis de datos",
    "Estadistica": "Estadística",
    "Hacking etico": "Hacking ético",
    "Soporte tecnico": "Soporte técnico",
    "Diseno grafico": "Diseño gráfico",
    "Edicion de video": "Edición de video",
    "Fotografia": "Fotografía",
    "Metodologias agiles": "Metodologías ágiles",
    "Gestion de proyectos": "Gestión de proyectos",
    "Facturacion": "Facturación",
    "Nomina": "Nómina",
    "Auditoria": "Auditoría",
    "Tesoreria": "Tesorería",
    "Atencion al cliente": "Atención al cliente",
    "Comercio electronico": "Comercio electrónico",
    "Logistica": "Logística",
    "Comunicacion asertiva": "Comunicación asertiva",
    "Resolucion de problemas": "Resolución de problemas",
    "Pensamiento critico": "Pensamiento crítico",
    "Gestion del tiempo": "Gestión del tiempo",
    "Negociacion": "Negociación",
    "Trabajo bajo presion": "Trabajo bajo presión",
    "Ingles": "Inglés",
    "Frances": "Francés",
    "Portugues": "Portugués",
    "Aleman": "Alemán",
    "Mandarin": "Mandarín",
}

# Tambien son palabras o letras comunes: solo cuentan escritas exactamente asi
# y como elemento de una lista ("Python, Go, R"), no en medio de una frase
LIST_ONLY = {
    "C": "C",
    "R": "R",
    "Go": "Go",
    "Swift": "Swift",
    "Express": "Express",
    "Spring": "Spring Boot",
    "Word": "Microsoft Word",
    "Access": "Microsoft Access",
    "Unity": "Unity",
    "Rails": "Ruby on Rails",
    "Lean": "Lean",
    "Helm": "Helm",
    "Notion": "Notion",
    "Spark": "Apache Spark",
    "Node": "Node.js",
    "Compras": "Compras",
    "Cartera": "Cartera",
    "Redes": "Redes",
    "Italiano": "Italiano",
}


def _strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


def _key(text: str) -> str:
    return re.sub(r"[\s-]+", "", text.lower())


def _build_aliases() -> dict[str, tuple[str, str]]:
    """clave -> (variante, nombre que se guarda)."""
    aliases = {}
    for block in SKILLS.values():
        for line in filter(None, map(str.strip, block.splitlines())):
            name, _, variants = line.partition(": ")
            for alias in [name, *filter(None, variants.split(", "))]:
                if alias not in LIST_ONLY:
                    aliases.setdefault(_key(alias), (alias, ACCENTED.get(name, name)))
    return aliases


_ALIASES = _build_aliases()

# De la mas larga a la mas corta: "SQL Server" gana a "SQL", y "React Native" a "React"
_ALIAS_PATTERN = re.compile(
    r"(?<![\w.@])(?:"
    + "|".join(
        r"[\s-]*".join(re.escape(part) for part in re.split(r"[\s-]+", alias))
        for alias, _ in sorted(_ALIASES.values(), key=lambda item: -len(item[0]))
    )
    + r")(?![\w+#@]|\.com\b)",
    re.IGNORECASE,
)

_LIST_PATTERN = re.compile(
    r"(?:^|[,;|•·●▪*/(:\t-]|\b(?:y|e|and)\b)[ ]*(?P<item>"
    + "|".join(sorted(LIST_ONLY, key=len, reverse=True))
    + r")[ ]*(?=$|[,;|•·●▪*/)\t]|\.(?:\s|$)|\b(?:y|e|and)\b)",
    re.MULTILINE,
)

# Las direcciones web y correos no son habilidades (github.com/usuario)
_LINKS = re.compile(r"https?://\S+|www\.\S+|\S+@\S+|\b[\w-]+\.(?:com|org|io|dev|co)/\S*", re.IGNORECASE)


def extract_skills(text: str) -> list[str]:
    """Habilidades encontradas, sin repetir y en el orden en que aparecen."""
    text = _LINKS.sub(" ", _strip_accents(text))

    found = [(m.start(), _ALIASES[_key(m.group())][1]) for m in _ALIAS_PATTERN.finditer(text)]
    found += [(m.start("item"), LIST_ONLY[m.group("item")]) for m in _LIST_PATTERN.finditer(text)]

    return list(dict.fromkeys(name for _, name in sorted(found)))
