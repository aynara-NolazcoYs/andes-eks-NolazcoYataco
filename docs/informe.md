# Despliegue de Andes Market en Amazon EKS

Instituto: Instituto de Educación Superior Privado Valle Grande

Carrera: Análisis de Sistemas Empresariales

Unidad didáctica: Orquestadores y Automatización de Software

Estudiante: Aynara Yasumi Nolazco Yataco

Docente: Jean Carlos Simón Rojas

Repositorio: Andes Market en GitHub

Lugar y fecha: Cañete, 4 de diciembre de 2026

## Resumen ejecutivo

En esta actividad desplegué Andes Market en un clúster de Amazon EKS. La tienda permite consultar y guardar productos, y utiliza una base de datos para conservarlos. Organicé los componentes para que puedan trabajar juntos y comprobé que la aplicación estuviera disponible desde internet.

También probé el aumento y la reducción automática de las copias de la aplicación cuando recibió más solicitudes. Después actualicé la versión de la API y comprobé que podía volver a una versión estable cuando una imagen no estaba disponible.

## Cómo está organizada la aplicación

La tienda recibe las visitas desde un balanceador público. Este envía las solicitudes a los componentes de la aplicación que funcionan dentro del clúster. La API consulta la base de datos para mostrar y guardar los productos. Los archivos de la aplicación se guardan en un registro privado de imágenes.

Los servidores de la aplicación están en redes privadas. La red pública permite recibir visitas, y una puerta de salida permite que los servidores privados se comuniquen con los servicios necesarios. La configuración también usa permisos temporales para que los servicios y las automatizaciones se conecten a AWS sin guardar claves dentro del proyecto.

## Evidencias de la actividad

### Fase uno. Red

La red del proyecto se creó en la región de Ohio. Tiene cuatro subredes repartidas entre dos zonas. Dos son públicas y dos son privadas. Las subredes públicas permiten recibir tráfico y las privadas mantienen los servidores de la aplicación apartados del acceso directo desde internet.

La captura muestra la red del proyecto y las cuatro subredes. Terraform creó los recursos de red y sus rutas.

![Red de Andes Market con cuatro subredes públicas y privadas](evidencias/fase-1-vpc-subnets.png)

La siguiente captura muestra la creación inicial de la red y del clúster.

![Creación de la red y el clúster](evidencias/fase-1-2-apply.png)

### Fase dos. Clúster

El clúster se llama Andes EKS Nolazco Yataco. Al verificarlo, los servidores aparecieron listos para ejecutar la aplicación. Se agregó temporalmente un servidor adicional para tener espacio suficiente durante la configuración de los registros.

![Servidores del clúster listos para trabajar](evidencias/fase-2-nodes-recortada.png)

### Fase tres. Herramientas de apoyo

Se instalaron las herramientas necesarias para recibir el tráfico, conectar los discos y medir el uso de los servidores. Las comprobaciones mostraron que estas herramientas estaban activas.

![Herramientas del clúster funcionando](evidencias/fase-3-kube-system.png)

También se revisó el uso de memoria y procesador de los servidores.

![Uso de los servidores del clúster](evidencias/fase-3-top-nodes.png)

### Fase cuatro. Imágenes de la aplicación

Las imágenes de la tienda y de la API se guardaron en el registro privado de AWS en Ohio. Se revisaron las imágenes para conocer los avisos de seguridad antes de usarlas.

![Repositorios privados de la tienda y la API](evidencias/fase-4-ecr-repositories.png)

![Versiones de las imágenes guardadas](evidencias/fase-4-ecr-images.png)

Los análisis encontraron avisos de seguridad en ambas imágenes. Por eso, los resultados se deben tener en cuenta antes de usar estas imágenes en un servicio público.

![Resultados del análisis de las imágenes](evidencias/fase-4-ecr-scan.png)

### Fase cinco. Tienda y base de datos

La tienda y la API quedaron funcionando junto con la base de datos. Se agregó un producto de prueba y luego se comprobó que aparecía en el catálogo. La base de datos conserva la información aunque su servidor se reinicie.

![Componentes de la tienda funcionando](evidencias/fase-5-6-k8s-resources-ingress.png)

![Producto de prueba en el catálogo](evidencias/fase-5-producto-catalogo.png)

### Fase seis. Acceso a la tienda

La tienda quedó disponible en una dirección pública de AWS. Al abrirla en el navegador se pudo ver el catálogo de Andes Market.

![Tienda Andes Market abierta en el navegador](evidencias/fase-6-frontend-alb.png)

### Fase siete. Aumento automático de capacidad

Se enviaron muchas solicitudes a la API para probar el ajuste automático. Durante la prueba, la cantidad de copias de la API aumentó hasta seis. Al detener las solicitudes, volvió a dos copias. Las peticiones de prueba se completaron sin errores.

![La aplicación aumentó sus copias durante la prueba](evidencias/fase-7-hpa-scale-up.png)

### Fase ocho. Actualización y recuperación

Se publicó una nueva versión de la API. Durante la actualización la tienda siguió respondiendo y las dos copias terminaron usando la nueva versión.

![Nueva versión de la API funcionando](evidencias/fase-8-api-rollout-v1.1.0.png)

Se comprobó que la tienda seguía respondiendo mientras se hacía el cambio.

![La tienda respondió durante la actualización](evidencias/fase-8-api-curl-zero-downtime.png)

Luego se probó una versión que no estaba guardada en el registro. La nueva copia no pudo iniciarse, pero las copias que ya funcionaban siguieron disponibles. Se restauró la versión estable y la API volvió a funcionar. Falta agregar una captura del resultado de la restauración.

![Aviso al intentar usar una versión no disponible](evidencias/fase-8-api-errimagepull.png)

![Detalle del problema al descargar la versión](evidencias/fase-8-api-pull-diagnostic.png)

### Fase nueve. Automatización y registros

Se publicó el proyecto en GitHub y se preparó una automatización para construir y publicar nuevas versiones de la API. También se creó en AWS el permiso para que GitHub pueda realizar ese trabajo sin guardar claves permanentes.

Se corrigió el permiso entre GitHub y AWS. La automatización terminó correctamente: preparó una nueva imagen de la API, la guardó en el registro de AWS y actualizó la aplicación. Al finalizar, las dos copias de la API estaban listas.

![Automatización de GitHub completada correctamente](evidencias/fase-9-actions-exitoso.png)

Se habilitó el envío de registros de la aplicación a CloudWatch. Falta agregar una captura de esos registros en la consola de AWS.

## Lo que aprendí

Los servidores privados no reciben conexiones directas desde internet. La puerta de salida les permite comunicarse con otros servicios cuando lo necesitan.

La aplicación puede aumentar la cantidad de copias cuando recibe más solicitudes. Para tomar esa decisión necesita información sobre el uso de los servidores.

La base de datos conserva los productos aunque se reinicie el componente que la utiliza. Por eso es importante guardar sus datos en un disco persistente.

Las comprobaciones de disponibilidad ayudan a decidir cuándo una copia puede recibir visitas y cuándo necesita reiniciarse.

Los permisos temporales permiten que la aplicación y las automatizaciones accedan a AWS sin guardar claves permanentes en el código.

## Problemas encontrados

La base de datos necesitó una carpeta de datos separada dentro del disco persistente para iniciar correctamente. Después de ajustar su configuración, quedó funcionando y conservó los datos.

Durante la prueba de aumento automático, el clúster necesitó espacio adicional para iniciar todas las copias. Se agregó temporalmente un servidor y la aplicación pudo completar la prueba.

La automatización necesitó que el permiso de AWS coincidiera con la identidad completa del repositorio en GitHub. Se ajustó esta configuración para volver a probar la publicación automática.

## Costo y cierre

El clúster y sus recursos de red pueden generar costos mientras permanezcan activos. La actividad todavía requiere revisar el costo estimado y completar la limpieza de los recursos cuando ya no se necesiten.
