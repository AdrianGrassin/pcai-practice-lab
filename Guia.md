# PCAI · Guía de Adrián para el domingo

**Meta de la sesión**. Que Thijs pueda entrenar y servir un modelo, enseñar dos pruebas de que funciona y localizar un fallo delante del cliente. El laboratorio reproduce tareas en local. No presupone acceso a HPE.

## Qué preparar primero

1. **Si solo tienes una hora**, abre START.md, prepara el entorno antes y ensaya la sección 4 del notebook. Conserva el ejemplo de entrada correcta y el de error 400. La primera vez puede tardar por las descargas.
2. **Si tienes otra hora**, ensaya el contenedor y el clúster local de START.md. Provoca una etiqueta de imagen inexistente y una petición de CPU imposible. Que Thijs señale la línea de Events que explica cada caso.
3. **Si tienes otra media hora**, prepara las cuatro notas de rag.py y abre Unsloth en el equipo que vaya a ejecutar el cliente. Ten un modelo de chat pequeño descargado. Si tu instalación es solo la librería de entrenamiento, usa Studio o Desktop para obtener el servidor local.
4. Deja Ray, Feast y Spark como explicación oral. Si se atasca la instalación, sigue con SQL y MLflow.

## Una hora de trabajo de un científico de datos

| Minutos | Acción de Thijs | Pregunta que le haces |
|---|---|---|
| 0–10 | Separar entrenamiento, validación y prueba | ¿Por qué no escoger el ganador mirando el test? |
| 10–30 | Entrenar tres bosques y observar MLflow | ¿Qué cambió y qué quedó fijo? |
| 30–40 | Registrar y volver a cargar el ganador | ¿Qué versión estamos usando? |
| 40–55 | Arrancar el servidor y enviar dos filas | ¿Coinciden las predicciones locales y remotas? |
| 55–60 | Omitir una columna y leer la respuesta | ¿Qué dato le pedirías al cliente antes de escalar? |

### MLflow con un ejemplo que ya conoces

Piensa en tus pruebas de detección SAR. El experimento agrupa una pregunta, por ejemplo si el troceado mejora el recall. Cada ejecución o *run* guarda parámetros como resolución, versión del conjunto de datos y semilla, métricas como recall o latencia, y artefactos como pesos o una matriz de confusión. Una comparación útil mantiene fijo el conjunto de evaluación. Un registro asigna versiones a modelos concretos. Publicar una versión no arranca un proceso de inferencia.

En el laboratorio, dos profundidades pueden empatar. Elegimos la menor por simplicidad. La muestra es pequeña. Un acierto más cambia la puntuación del test en 1/30. Para volver atrás, detén serve.py, escribe en winner.txt la URI de una versión anterior existente, reinicia y verifica con la misma muestra. Solo se carga el tipo de árbol del modelo entrenado por vosotros. No uséis artefactos de procedencia desconocida.

## Datos y recuperación

**S3**. Imagina guardar cuav_0062.bin en un bucket llamado vuelos y usar la clave tenerife/2026/cuav_0062.bin. La clave completa identifica el objeto. Para leerlo necesitas endpoint, identidad y permiso de lectura. Poder listar un bucket y leer un objeto son permisos distintos. Moto simula operaciones en memoria sin tráfico a AWS. Al salir del bloque se pierde el bucket.

**SQL y NoSQL**. SQL es un lenguaje de consulta. En la práctica, SQLite permite relacionar clientes e incidencias mediante identificadores. MongoDB permite guardar documentos con estructuras variables. Una base vectorial busca por distancia o similitud entre vectores. Un mismo documento puede guardar texto, permisos, versión y un vector. MongoDB también ofrece búsqueda vectorial. Es una capacidad que se puede añadir a una base documental.

**Ejemplo de RAG**. Un usuario pregunta cuándo escalar una incidencia. Primero filtras las fuentes permitidas para ese usuario, luego recuperas fragmentos y pasas los mejores al LLM. El ejemplo usa solo documentos públicos ficticios sin permisos. Con TF-IDF se solapan términos. Con embeddings semánticos se pueden recuperar paráfrasis. La distancia por sí sola no certifica que la respuesta esté en el texto.

| Prueba | Resultado que buscar |
|---|---|
| Why is my GPU pod Pending? | capacity entre los dos primeros |
| My GPU ran out of CUDA memory | training entre los dos primeros |
| When should an unresolved case go to a specialist? | Buscar support y comparar métodos |
| What is the holiday allowance? | El generador debería contestar Unknown |

Anota cuántas de las tres preguntas con respuesta recuperan el documento correcto entre los dos primeros. Después comprueba si el generador responde fielmente y cita la fuente. Si el documento está ausente, revisa índice, fragmentación y consulta. Si aparece pero el modelo inventa, revisa instrucciones y generación. Cuatro preguntas sirven para depurar, no para certificar calidad.

**Lectura**. Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), NeurIPS 2020. Mira la figura 1 y la sección 2. Explica qué parte está en los pesos y qué parte se recupera de una memoria externa. El artículo entrena componentes y combina probabilidades de varios pasajes. El laboratorio inserta texto recuperado en el prompt y mantiene fijo el modelo.

## P2 · Cómo explicarlo al cliente

| Herramienta | Ejemplo de uso y límite |
|---|---|
| Helm | Una plantilla parametrizada, el chart, genera varios recursos Kubernetes. Cambias el número de réplicas en los valores y revisas el YAML con helm template. Una instalación concreta se llama release. |
| GPU scheduling | El pod solicita un recurso como nvidia.com/gpu. El planificador busca un nodo elegible con unidades anunciadas disponibles. Tener VRAM libre no implica que Kubernetes pueda asignarte una GPU. |
| MIG | Una GPU compatible se divide en instancias con memoria y cómputo aislados. Útil para servir varios modelos pequeños. Una partición puede quedarse corta aunque la tarjeta completa tenga memoria. En la 5070 Ti no se practica MIG. |
| Kubeflow | Conjunto de proyectos de ML sobre Kubernetes. Notebooks para explorar, Pipelines para repetir pasos en contenedores, Katib para probar hiperparámetros. MLflow puede registrar los resultados de esos pasos. |
| KServe | Declaras un servicio de inferencia sobre Kubernetes. Si el modelo no está listo, inspecciona el estado del servicio, sus pods y el acceso a los pesos. |
| MLIS | HPE Machine Learning Inferencing Software. Capa de HPE para desplegar y gestionar inferencia. Verifica los formatos, motores y versión disponibles en la instalación del cliente. |
| vLLM | Motor de inferencia de LLM. Compara tiempo hasta el primer token, tokens por segundo y peticiones simultáneas. A más contexto y concurrencia, mayor presión sobre la memoria de la KV cache. |
| NVIDIA AI Enterprise y NIM | La primera es una suite empresarial. NIM empaqueta inferencia con una API y configuraciones de ejecución. Puede incorporar vLLM. Pregunta por soporte, GPU, licencia y modelo admitido. |
| Airflow | Orquesta tareas con dependencias. Cada noche descarga incidencias, valida columnas y actualiza un informe. Si falla la validación, evita publicar datos incorrectos. Un reintento debe evitar duplicados. |
| Spark | Divide transformaciones de grandes volúmenes entre ejecutores. Si el CSV cabe en memoria y Pandas tarda segundos, mide antes de asumir el coste de un clúster. |
| LlamaIndex y LangChain | El primero facilita conectar, indexar y consultar datos. El segundo ayuda a componer llamadas a modelos, recuperación y herramientas. Se solapan. En rag.py identifica los pasos que sustituiría una librería. |
| AuthN, AuthZ y SSO | Autenticación verifica quién eres. Autorización decide si puedes leer nóminas. SSO permite reutilizar un inicio de sesión entre aplicaciones. Poder entrar al portal no implica poder consultar todos los datos. |
| NLP y LLMOps | NLP incluye tareas como clasificar incidencias por texto. LLMOps incluye versionar prompts, modelos e índices, evaluar cambios y vigilar errores, latencia y coste. |

## P3 · Una frase y un caso para cada herramienta

| Nombre | Cuándo lo mencionarías |
|---|---|
| Ray | Quieres repartir 50 simulaciones de Python entre máquinas. Ray distribuye tareas y actores. Tune permite explorar parámetros y Serve desplegar aplicaciones. |
| Feast | Entrenas con el número de compras de los últimos 30 días y necesitas calcular la misma variable al predecir. Un feature store comparte definiciones y facilita obtener valores históricos sin usar datos futuros. |
| Livy | Un notebook remoto envía una tarea a Spark por HTTP. Livy abre sesiones o recibe trabajos. Spark ejecuta el cálculo. |
| Spark History Server | El trabajo de ayer tardó tres horas. Si guardaste los eventos, reconstruyes las etapas y buscas tareas lentas o movimientos excesivos de datos. |
| Spark Operator | Declaras en Kubernetes una aplicación Spark y el operador gestiona su ciclo de vida. No sustituye a Spark. |
| Presto / EzPresto | Un analista cruza mediante SQL tablas de varias fuentes con conectores. Evita preparar una copia central previa, aunque la consulta puede mover datos. EzPresto es la variante de HPE. |
| Superset | Un responsable visualiza el tiempo medio de resolución por cliente desde una fuente SQL. Si el gráfico tarda, comprueba primero la consulta y sus filtros. |
| Katib | Explora automáticamente profundidad y número de árboles para optimizar una métrica. Es la versión automatizada de vuestro bucle de tres pruebas. |
| Graph pipelines | Pregunta si se refieren a dependencias entre tareas, a procesar datos en forma de grafo o a un flujo de agentes. El resumen no concreta cuál. |

## Ensayo final en inglés

- “The customer can sign in but cannot read the bucket. What would you check?” Identidad efectiva, acción solicitada, recurso y política. Nunca pedir claves por correo.
- “The pod is Pending. Should we buy more GPUs?” Revisar eventos, recursos, cuota, restricciones y nodos antes de dimensionar.
- “The model is registered but the API fails. What evidence do you need?” Versión, URL, código HTTP, esquema, hora y logs sin datos sensibles.
- “How would you measure value in 90 days?” Acordar un caso y una línea base, validar con usuarios, medir tiempo ahorrado y errores, transferir la operación al equipo.

**Fuentes para profundizar** · [MLflow](https://mlflow.org/docs/latest/genai/serving) · [Kubernetes](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [Kubeflow](https://www.kubeflow.org/docs/) · [Feast](https://docs.feast.dev/) · [Ray](https://docs.ray.io/) · [Airflow](https://airflow.apache.org/docs/) · [Spark](https://spark.apache.org/docs/latest/) · [HPE](https://developer.hpe.com/platform/hpe-private-cloud-ai/home/) · [MongoDB Vector Search](https://www.mongodb.com/docs/vector-search/)
