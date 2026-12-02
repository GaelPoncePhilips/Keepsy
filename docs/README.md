# Proyecto de Programación: Keepsy

## ¿Qué es Keepsy?

Keepsy es una red social de fotografías que permite a los usuarios publicar posts y reels, subir stories que desaparecen después de 24 horas, seguir a otras cuentas, dar likes, comentar, enviar mensajes y compartir álbumes.

## Pantallas y funcionalidades del Frontend

# Pantalla principal

En la pantalla principal se muestran las publicaciones y las historias de los usuarios que seguimos. De esta manera, al ingresar a la aplicación podemos ver las fotos, videos y momentos que comparten nuestros amigos y otras cuentas de nuestro interés, sin necesidad de entrar individualmente a cada perfil.

En esta pantalla se encuentra la barra de navegación inferior, desde la cual podemos acceder a las distintas funcionalidades de la aplicación:

- Inicio:permite regresar a la pantalla principal, donde aparecen las historias y publicaciones de las personas que seguimos.

- Buscar (lupa):permite buscar otros usuarios y explorar contenido relacionado con distintos intereses. A través de esta sección podemos encontrar nuevas cuentas para seguir y publicaciones que nos interesen.

- Crear (+): permite crear y subir distintos tipos de contenido a la plataforma. Desde esta opción podemos realizar una publicación de foto, crear un reel, subir una historia o crear un álbum colaborativo.

- Reels: permite visualizar reels publicados por distintos usuarios. Además, desde el perfil existe una opción que permite bloquear la visualización de reels, para que el usuario pueda decidir si desea utilizar esta funcionalidad o no.

- Perfil: permite acceder al perfil personal del usuario, donde se organiza y se muestra el contenido que publicó, sus álbumes, los reels y otras funcionalidades.

# Perfil del usuario

Dentro del perfil de cada usuario se encuentran distintas secciones que permiten organizar y acceder al contenido de una manera más ordenada.

- Publicaciones:muestra las fotos y publicaciones que el usuario subió a su perfil.

- Reels:ontiene los reels que el usuario publicó, permitiendo acceder a ellos de manera separada de las publicaciones tradicionales.

- Álbumes:muestra los álbumes que el usuario creó, aquellos en los que fue invitado y los álbumes en los que participa como colaborador. Esto permite reunir y acceder fácilmente a los recuerdos compartidos con otras personas.

- Republicaciones:permite visualizar las publicaciones de otros usuarios que el perfil decidió republicar, para compartirlas nuevamente con sus seguidores.

- Archivo de historias: almacena las historias que el usuario publicó anteriormente y que ya no se encuentran visibles para los demás después de las 24 horas. De esta forma, el usuario puede volver a ver sus historias pasadas y acceder a ellas cuando lo desee o cuando quiera crear una destaacada.

## Algoritmos

Keepsy incorpora diferentes algoritmos que permiten organizar, seleccionar y recomendar contenido dentro de la aplicación. Estos mecanismos buscan mejorar la experiencia de los usuarios, facilitando tanto la visualización de publicaciones como el descubrimiento de nuevas cuentas, hashtags e intereses.

### 8.1. Sistema combinado de recomendación

Keepsy utiliza un sistema combinado de recomendación que integra diferentes mecanismos para seleccionar, organizar y sugerir contenido. Este sistema combina el feed cronológico, el recomendador de contenido, el filtrado colaborativo y la recomendación de cuentas y hashtags, utilizando diferentes criterios que se complementan entre sí.

- Feed cronológico: ordena las publicaciones según su fecha y hora de creación, mostrando primero las más recientes. Permite que el usuario visualice el contenido de las cuentas que sigue en orden temporal, facilitando el seguimiento de las publicaciones nuevas.

- Recomendador de contenido: selecciona publicaciones que pueden resultar interesantes para el usuario, teniendo en cuenta diferentes señales, como las interacciones realizadas, los likes, las cuentas que sigue y los temas con los que se relaciona dentro de la aplicación.

- Filtrado colaborativo: analiza las similitudes entre usuarios a partir de sus interacciones e intereses. Si dos usuarios presentan comportamientos similares, el sistema puede utilizar esa información para sugerir contenido que uno de ellos todavía no haya descubierto.

- Recomendación de cuentas y hashtags: permite descubrir nuevos perfiles y etiquetas temáticas a partir de los intereses y las interacciones del usuario. De esta manera, se facilita la búsqueda de cuentas y publicaciones relacionadas con distintos temas.

Estos mecanismos trabajan de manera complementaria, combinando criterios temporales, intereses individuales y similitudes entre usuarios. La información obtenida a partir de las interacciones puede contribuir a identificar contenido relacionado, sugerir nuevas cuentas y facilitar el descubrimiento de publicaciones. De esta manera, Keepsy busca ofrecer una experiencia de navegación que combine el acceso a publicaciones recientes con la posibilidad de encontrar contenido nuevo y relevante.

# Orden de Stories

El algoritmo de orden de Stories se encarga de organizar las historias que aparecen en la pantalla principal de la aplicación. Su objetivo es establecer un orden de visualización que facilite el acceso a las historias de las cuentas que el usuario sigue.Para determinar este orden, se pueden considerar distintos criterios, como la fecha de publicación y la frecuencia de interacción con determinadas cuentas. Esto permite organizar las historias teniendo en cuenta tanto su antigüedad como la relación del usuario con quienes las publican.De esta manera, el sistema busca mejorar la navegación dentro de la sección de Stories, facilitando que el usuario encuentre las historias que pueden resultarle más interesantes.

## Diferencial del proyecto

Nuestro diferencial consiste en la posibilidad de crear albumes compartidos. Una persona puede crear un álbum de un evento, viaje, cumpleaños o cualquier momento especial e invitar a otras personas para que también puedan agregar sus fotos.

De esta manera, todos los participantes pueden reunir sus recuerdos en un mismo lugar y el álbum puede ser visto por los seguidores de las personas que colaboran en él. Esto permite que las fotos no queden solamente en la cuenta de una persona, sino que los recuerdos puedan compartirse y construirse entre varias personas.

Otro diferencial que incorporamos en Keepsy es la posibilidad de modificar el orden de las historias destacadas del perfil mediante el sistema de arrastrar y soltar (drag and drop).

A diferencia de otras plataformas en las que el orden de las destacadas puede estar limitado por la forma en que fueron creadas o agregadas, en Keepsy el usuario puede elegir cómo organizarlas. Para hacerlo, simplemente debe deslizar o arrastrar la historia destacada que desea cambiar y moverla hasta la posición en la que quiere ubicarla.

Esta funcionalidad permite personalizar aún más el perfil, ya que el usuario puede decidir cuáles destacadas quiere mostrar primero, organizar sus recuerdos según sus preferencias y modificar el orden cuando lo desee, sin necesidad de eliminar ni volver a crear las destacadas.

## Desarrollo del Frontend

Para realizar el frontend de la aplicación utilizamos Claude, que nos ayudó a desarrollar la parte visual y la interfaz con la que interactúan los usuarios.

## Opinión personal – Kiara

En mi opinión, fue un gran proyecto final, ya que me permitió aprender mucho más sobre cómo se desarrolla y se organiza una aplicación. A lo largo del proyecto pude comprender mejor cómo se relacionan las distintas partes de una aplicación y todo el trabajo que hay detrás de una plataforma que usamos cotidianamente. También me gustó porque pude darme cuenta de que, con los conocimientos que fui adquiriendo,puedo crear una aplicación desde cero y no solamente utilizar las que ya existen. Considero que lo aprendido me puede servir en el futuro para desarrollar una idea que me gustaría llevar a cabo o facilitar una tarea.El proyecto tambien me permitió entender que la programación no consiste solamente en escribir código, sino también en pensar ideas, organizarse, resolver problemas y transformar algo que imaginamos en un proyecto real. 

## Opinión personal – Sardi

En mi opinión, hacer este trabajo práctico fue una muy buena experiencia porque me gustó seguir aprendiendo sobre programación y entender mejor temas como los métodos. Con el desarrollo de Keepsy pude llevar lo que vimos en clase a la práctica y ver cómo se utilizan los métodos en un proyecto real y cómo se conectan entre sí para que toda la aplicación funcione.

Además, armar la parte visual con la ayuda de Claude me sirvió para ver cómo se organiza una aplicación por dentro y cómo se une el diseño con la programación. Durante el trabajo me di cuenta de que crear una app no es solamente escribir código, sino también ordenar las ideas, pensar en qué necesita el usuario y buscar soluciones cuando algo no sale.

## Opinión personal – Santos

En mi opinión, realizar este proyecto fue una experiencia muy interesante porque me permitió aplicar los conocimientos que fuimos aprendiendo durante las clases y conocer nuevas herramientas. Me gustó poder formar parte del desarrollo de Keepsy y ver cómo una idea puede convertirse en una aplicación con distintas funcionalidades. También me resultó interesante comprender cómo se organizan las diferentes partes de una app y cómo se conectan para que funcione correctamente.

Además, aprendí sobre la importancia del frontend y de crear una interfaz que sea fácil de utilizar. La ayuda de Claude fue útil para desarrollar la parte visual y conocer nuevas formas de trabajar. Considero que este proyecto me sirvió para aprender cosas que antes no sabía, trabajar en equipo y entender mejor todo el proceso que hay detrás de una aplicación.

## Opinión personal – Gael

En mi opinión, Keepsy fue un proyecto muy completo porque no nos quedamos solo con una pantalla linda, sino que tuvimos que pensar la aplicación entera: qué hace el frontend, qué hace el backend, cómo se guardan los datos y cómo se conecta todo para que funcione. Aunque yo no uso redes sociales, me gustó que el diferencial no fuera una copia de lo que ya existe, sino los álbumes compartidos y el orden de las destacadas con drag and drop, porque son ideas pensadas desde lo que necesita el usuario y no solo desde lo que ya hacen otras plataformas.

También me sirvió para llevar lo que ya venía haciendo por mi cuenta, como Linux, servidores e IA en local, a un trabajo concreto de la escuela. Apliqué mis conocimientos con ComfyUI para generar imágenes en cantidades masivas y así llenar y testear la base de datos con contenido parecido al de una app real, sin tener que subir fotos a mano. Ver el repositorio crecer, ordenar el código en carpetas, tener datos de prueba y preparar el despliegue en mi propio servidor me hizo entender que una app no termina cuando "anda en mi compu".

Usar Claude para el frontend fue una gran ayuda, pero me di cuenta de que una herramienta no reemplaza entender lo que se está construyendo: hay que saber qué pedir, revisar lo que devuelve y corregirlo cuando algo falla. Para mí, programar es sobre todo ir resolviendo problemas de a uno, y este proyecto me dejó con ganas de seguir armando cosas más grandes.