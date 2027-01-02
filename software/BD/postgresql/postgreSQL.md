# PostgreSQL

Apuntes para esta máquina: **Pop!_OS 24.04** (basada en Ubuntu), con **PostgreSQL 16** ya instalado y el servicio en marcha.

[Curso de Postgresql - Youtube](https://youtu.be/XCzVovZUm60)

Fuentes: [Qué es PostgreSQL](https://www.postgresql.org/docs/16/intro-whatis.html), [descarga para Ubuntu](https://www.postgresql.org/download/linux/ubuntu/), [autenticación peer](https://www.postgresql.org/docs/16/auth-peer.html), [puerto y escucha](https://www.postgresql.org/docs/16/runtime-config-connection.html), [quién puede entrar](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html), [cómo entrar a la base](https://www.postgresql.org/docs/16/tutorial-accessdb.html), [crear una base](https://www.postgresql.org/docs/16/tutorial-createdb.html), [`CREATE DATABASE`](https://www.postgresql.org/docs/16/sql-createdatabase.html), [`psql`](https://www.postgresql.org/docs/16/app-psql.html), [pgAdmin](https://www.pgadmin.org/), [DBeaver](https://dbeaver.io/), [TablePlus](https://tableplus.com/) y [DataGrip](https://www.jetbrains.com/datagrip/).

## Módulo 1: Introducción

### Qué es

PostgreSQL (se dice «Postgres») es una base de datos **relacional**. La documentación la llama objeto-relacional: sigue siendo relacional, y además deja definir tipos de datos propios.

#### Qué significa que sea relacional

«Relacional» describe **cómo se organizan los datos**. En este modelo cada tabla es una relación: un conjunto de filas con las mismas columnas. Las tablas se enlazan con un número compartido, no copiando el mismo texto en todos lados.

Un cliente y sus pedidos, en Postgres, van en dos tablas:

```text
clientes                         pedidos
┌────┬────────┐                  ┌────┬────────────┬─────────┐
│ id │ nombre │                  │ id │ cliente_id │ total   │
├────┼────────┤                  ├────┼────────────┼─────────┤
│ 1  │ Ana    │                  │ 10 │ 1          │ 12.00   │
│ 2  │ Luis   │                  │ 11 │ 1          │  4.50   │
└────┴────────┘                  └────┴────────────┴─────────┘
```

Ana está escrita **una vez**. Los pedidos 10 y 11 no repiten su nombre: `cliente_id = 1` apunta a la fila de Ana. Si Ana cambia de nombre, se cambia una fila y los pedidos siguen siendo suyos. La base puede impedir un pedido cuyo `cliente_id` no exista.

Antes de guardar nada se decide la forma: qué tablas hay, qué columnas, y de qué tipo es cada una (texto, número, fecha). Después cada fila nueva tiene que caber en esa forma. Para leer y cruzar tablas se usa SQL.

#### Qué sería no relacional

Una base no relacional no parte de tablas enlazadas. Cada registro suele llevar consigo todo lo que necesita. El mismo ejemplo, como documentos sueltos:

```text
{ "client": "Ann",  "amount": 12.00 }
{ "client": "Ann",  "amount":  4.50 }
{ "client": "Luke", "amount":  9.00 }
```

«Ann» va repetida en cada pedido. No hay una fila de clientes a la que apuntar, ni una forma fija que todos los documentos deban cumplir: uno puede traer un teléfono y el siguiente no. No se consultan con SQL. Sirven cuando los registros son muy distintos entre sí o cuando se lee cada documento entero, sin cruzarlo con otros.

Postgres puede guardar un JSON dentro de una columna. El sitio de los datos sigue siendo la tabla, así que la base sigue siendo relacional.

Es de código abierto: se puede usar, modificar y repartir sin pagar, para uso personal, de clase o de trabajo. Sirve para una lista pequeña o para una aplicación grande. Un cambio se confirma entero o no se confirma, y varias personas pueden escribir a la vez sin pisarse.

### Arquitectura general

La arquitectura general explica cómo está organizado PostgreSQL: qué programas participan, qué procesos se ejecutan, qué memoria usan y dónde se guardan los datos.

#### 1. Cliente y servidor

En el día a día hay dos programas. Uno guarda los datos y el otro sirve para pedirlos. Aquí «cliente» es ese programa, no la persona de la tabla `clientes`.

- El **servidor** es el programa de PostgreSQL que queda encendido en segundo plano. En esta máquina lo arranca el servicio `postgresql`.  
	
	Es el único que abre los archivos de `/var/lib/postgresql/16/main/`. Escucha por el enchufe (socket) local y por el puerto **5432**. Si el servicio está parado, los archivos siguen en el disco, pero nadie puede consultarlos.
	
	El servidor no es el ordenador. El ordenador puede llamarse servidor cuando otros equipos se conectan a él. En estos apuntes, servidor es el programa. Cliente y servidor están los dos en este Pop!_OS.

- El **cliente** es cualquier programa que se conecta al servidor, le manda una orden SQL y muestra la respuesta.  
	
	El cliente de la terminal se llama `psql`: por eso el trabajo de cada día empieza con `sudo -u postgres psql`. Una aplicación hecha en otro lenguaje, o un programa con ventanas, también son clientes. Varios pueden hablar con el mismo servidor a la vez.

```mermaid
flowchart LR
  tu["Tú"] -->|"sudo -u postgres psql"| psql["Cliente: psql"]
  app["Una aplicación"] --> otro["Otro cliente"]
  psql -->|"SQL"| servidor["Servidor PostgreSQL\npuerto 5432"]
  otro -->|"SQL"| servidor
  servidor -->|"lee y escribe"| datos["/var/lib/postgresql/16/main"]
```

El comando del diagrama, de izquierda a derecha:

```bash
# Cómo entrar
sudo -u postgres psql
```

`sudo`
Ejecuta el programa que va al final con otra identidad. Tu usuario de todos los días no es el dueño del servidor, así que hace falta este paso para poder entrar.

`-u`
Bandera de `sudo`. La `u` viene de *user* (usuario). Avisa que la palabra siguiente es el nombre de la cuenta con la que hay que ejecutar el programa. Sin `-u`, `sudo` usaría la cuenta de administrador `root`.

`postgres`
El nombre que lee `-u`. Es la cuenta de Linux que se creó al instalar PostgreSQL, la misma que arranca el servidor. No es una contraseña ni el nombre de una base.

`psql`
El programa que `sudo` pone en marcha. Es el cliente de la terminal: se conecta al servidor que ya está encendido y deja el prompt para escribir SQL.

#### 2. Procesos

- **Proceso principal (postmaster):** escucha las conexiones y arranca los demás procesos.
- **Backend:** uno por cada conexión. Ejecuta las consultas de ese cliente.
- **Procesos de fondo:** *checkpointer*, *background writer* y *WAL writer* escriben en disco; *autovacuum* limpia las filas obsoletas.

Para verlos, dentro de `psql`:

```sql
SELECT pid, backend_type FROM pg_stat_activity;
```

#### 3. Memoria

- **Compartida:** la usan todos los procesos. Lo principal es `shared_buffers`, la caché de páginas de tablas e índices.
- **Privada:** propia de cada proceso. Por ejemplo, `work_mem` se usa para ordenar y combinar datos.

#### 4. Almacenamiento

En `/var/lib/postgresql/16/main/` están los archivos de datos y el **WAL** (*Write-Ahead Log*), un diario donde se anotan los cambios.

#### 5. Qué pasa en un UPDATE

1. El cliente envía la orden.
2. El backend busca la página en memoria; si no está, la lee del disco.
3. Modifica la página en memoria y anota el cambio en el WAL.
4. Al hacer `COMMIT`, el WAL se asegura en disco (configuración por defecto).
5. El archivo de datos se actualiza más tarde.

Si se corta la luz, PostgreSQL usa el WAL para recuperar los cambios confirmados.

#### Resumen

El cliente pide y el servidor atiende cada conexión con un proceso propio. Trabaja en memoria para ir más rápido y protege los cambios con el WAL.

## Módulo 2: Instalación y configuración en Linux

En Pop!_OS y Ubuntu el paquete ya viene en los repositorios del sistema. Con esto basta:

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

`postgresql` instala el servidor. `postgresql-contrib` añade utilidades extra que casi siempre conviene tener. Al terminar, el sistema crea el servicio, lo arranca y deja un clúster listo. No hace falta configurar nada para empezar.

```bash
# Comprobar que está vivo:
pg_lsclusters

$ pg_lsclusters
Ver Cluster Port Status Owner    Data directory              Log file
16  main    5432 online postgres /var/lib/postgresql/16/main /var/log/postgresql/postgresql-16-main.log
```

En esta máquina la salida es un clúster `16 / main`, puerto `5432`, estado `online`.

Si más adelante quieres una versión distinta de la que trae Pop!_OS, el proyecto publica su propio repositorio: [postgresql.org/download/linux/ubuntu](https://www.postgresql.org/download/linux/ubuntu/). Para estos apuntes no hace falta; la 16 del sistema es la que se usa aquí.

### Dónde se empieza a trabajar

No se editan los archivos de datos a mano. Se entra con `psql` y se escriben órdenes SQL. Los archivos del disco solo importan para saber dónde está cada cosa.

Hay tres sitios. La versión y el nombre del clúster (`16` y `main`) salen en la ruta.

**Configuración.** Aquí se cambia el puerto, quién puede entrar y desde dónde. Es el sitio que se abre si hay que ajustar algo.

```text
/etc/postgresql/
└── 16/
    └── main/
        ├── conf.d/
        ├── environment
        ├── pg_ctl.conf
        ├── pg_hba.conf
        ├── pg_ident.conf
        ├── postgresql.conf 👈️👀
        └── start.conf
```

`postgresql.conf` es la configuración general (incluye el puerto). `pg_hba.conf` dice quién puede conectarse y si hace falta contraseña.

**Datos.** Aquí vive la base de verdad: tablas, índices y el registro de cambios. El dueño es el usuario del sistema `postgres`. Tu usuario normal no puede listar el interior, y no debe mover esos archivos.

```text
/var/lib/postgresql/
└── 16/
    └── main/
```

**Programas.** Los ejecutables de esta versión están aquí. `psql` también está en el `PATH`, así que se llama directo.

```text
/usr/lib/postgresql/16/
├── bin/
└── lib/
```

Dos carpetas más, por si hay que mirarlas:

- `/var/run/postgresql/` — el enchufe local por el que `psql` habla con el servidor sin salir de la máquina.
- `/var/log/postgresql/` — el registro. El de este clúster es `postgresql-16-main.log`.

Para arrancar, parar o ver el estado:

```bash
sudo systemctl status postgresql
sudo systemctl start postgresql
sudo systemctl stop postgresql
```

#### pg_hba.conf

HBA significa _Host-Based Authentication_. El archivo controla **quién puede conectarse, a qué base de datos, desde dónde y cómo debe demostrar su identidad**.

En Pop!_OS, con PostgreSQL 16 y el clúster `main`, está aquí:

```bash
# 1. Ir a la carpeta que contiene el archivo
cd /etc/postgresql/16/main

# 2. Comprobar dónde estás
pwd

# 3. Ver los archivos de la carpeta
tree -L 2

# 4. Leer el contenido de pg_hba.conf
sudo cat pg_hba.conf
```

Puedes confirmarlo y verlo así:

```bash
sudo -u postgres psql -c "SHOW hba_file;"
sudo cat /etc/postgresql/16/main/pg_hba.conf
```

Cada línea es una regla:

```
# TYPE  DATABASE  USER      ADDRESS        METHOD
local   all       postgres                 peer
local   all       all                      peer
host    all       all       127.0.0.1/32   scram-sha-256
```

|Campo|Significado|
|---|---|
|`TYPE`|`local` es por socket; `host` es por red (TCP/IP)|
|`DATABASE`|A qué base de datos se aplica|
|`USER`|A qué usuario de PostgreSQL|
|`ADDRESS`|Desde qué IP (solo en conexiones de red)|
|`METHOD`|Cómo se verifica la identidad|

Los métodos más comunes son:

- `peer`: tu usuario de Linux debe llamarse igual que el de PostgreSQL. Por eso usas `sudo -u postgres psql`.
- `scram-sha-256`: pide contraseña.
- `reject`: rechaza la conexión.
- `trust`: deja entrar sin comprobar nada, así que conviene evitarlo.

PostgreSQL lee las reglas de arriba abajo y usa **la primera que coincide**, por lo que el orden importa. Si la autenticación falla con esa regla, no prueba con las siguientes.

Si lo editas, haz antes una copia y recarga la configuración:

```bash
sudo cp /etc/postgresql/16/main/pg_hba.conf /etc/postgresql/16/main/pg_hba.conf.bak
sudoedit /etc/postgresql/16/main/pg_hba.conf
sudo systemctl reload postgresql
```

### Primer acceso con `psql`

```bash
sudo -u postgres psql
```

Cada parte hace una cosa. El detalle está debajo del diagrama de «Cliente y Servidor».

- `sudo` ejecuta el programa final con otra identidad.
- `-u` avisa que lo siguiente es el nombre de esa cuenta.
- `postgres` es la cuenta de Linux del servidor. Su carpeta personal es `/var/lib/postgresql`.
- `psql` abre la consola SQL.

El prompt `postgres=#` significa que estás dentro, como administrador de la base. Para salir: `\q`.

Primeras órdenes útiles, ya dentro:

```bash
SELECT version();
\h
\?
\l
\dt
\q
```

`SELECT version();` muestra la versión. `\l` lista las bases. `\q` cierra `psql`.

### Por qué al instalar no hay contraseña

Hay dos «postgres» distintos, y ninguno recibe una contraseña el día de la instalación.

1. **El usuario de Linux** `postgres` existe para que el servicio tenga dueño. No es una cuenta para iniciar sesión en el escritorio. Por eso no se le pone contraseña: entras en su nombre con `sudo`, y el que se identifica eres tú.
2. **El rol de la base** `postgres` es el administrador dentro de PostgreSQL. En las conexiones locales, Pop!_OS y Ubuntu usan el método **peer**: el servidor le pregunta al núcleo de Linux «¿qué usuario del sistema es este?» y, si el nombre coincide con el rol, deja pasar. No mira ninguna contraseña.

`sudo -u postgres psql` funciona por las dos cosas a la vez: `sudo` te convierte en el usuario de Linux `postgres`, y peer acepta esa conexión porque el nombre coincide.

Peer solo vale para conexiones locales (el enchufe de `/var/run/postgresql/`). Si te conectas por red, al puerto TCP, ese método no se usa. Ahí sí haría falta una contraseña, y como el rol no tiene ninguna, esa vía no entra hasta que la crees. Desde `psql`:

```sql
ALTER USER postgres PASSWORD 'a_password';
```

Hasta que no hagas eso, la forma normal de trabajar en esta máquina es `sudo -u postgres psql`.

### Puerto por defecto

**5432.** Es el puerto TCP que escucha el servidor. En esta instalación está escrito en `/etc/postgresql/16/main/postgresql.conf` (`port = 5432`) y `pg_lsclusters` lo confirma.

Por defecto solo acepta conexiones desde la propia máquina (`localhost`). Cambiar el puerto obliga a reiniciar el servicio.

### Conexiones desde otra máquina

Hoy el servidor solo acepta clientes de esta laptop. Para que entre otro equipo (el celular, pgAdmin en otra computadora) hay que abrir dos puertas: dónde escucha, y a quién se le deja pasar. Abrir la primera no abre la segunda.

Los dos archivos están en `/etc/postgresql/16/main/`. Hay que editarlos con `sudo`, porque son del usuario `postgres`.

**Dónde escucha:** `postgresql.conf`. La línea viene comentada, y comentada vale `localhost`:

```text
#listen_addresses = 'localhost'
```

Se le quita el `#` y se elige la dirección. `'*'` escucha en todas las redes de esta máquina, que es lo práctico en una laptop cuya IP cambia. También se puede poner solo la IP de la red de casa. El puerto sigue en la línea de abajo, `port = 5432`. Este cambio obliga a reiniciar:

```bash
sudo systemctl restart postgresql
```

**A quién se le deja pasar:** `pg_hba.conf`. Cada línea es una regla. Postgres usa la primera que coincide con la conexión; si ninguna coincide, la rechaza. Una regla de red tiene cinco campos: tipo, base, usuario, dirección del cliente y método. Para el celular, una sola IP y con contraseña:

```text
host    all    postgres    192.168.1.50/32    scram-sha-256
```

`host` es una conexión por red. `all` vale para cualquier base. `192.168.1.50/32` es un solo equipo; se cambia por la IP real del cliente. `scram-sha-256` pide la contraseña del rol y no la manda en claro. `peer` no sirve aquí: solo vale para programas de esta misma máquina.

Ese archivo se recarga sin cortar el servicio:

```bash
sudo systemctl reload postgresql
```

Antes de probar, el rol tiene que tener clave (`ALTER USER postgres PASSWORD '...'`). Si el cortafuegos de Pop!_OS está activo, también tiene que permitir el puerto `5432`. Conviene autorizar la IP del cliente o la red de casa, y no la red entera de internet.

## Módulo 3: Herramientas de PostgreSQL

### Clientes y herramientas

El servidor es uno. El cliente es el programa que se conecta, manda SQL y muestra la respuesta. `psql` es el que ya viene con la instalación. Los demás hacen el mismo trabajo con ventanas, o desde el código de una aplicación.

**`psql`.** El cliente oficial de la terminal. Viene con PostgreSQL. Es el que se abre con `sudo -u postgres psql`. Sirve para escribir SQL, ver las bases (`\l`) y salir (`\q`). No tiene ventanas.

**pgAdmin 4.** El cliente gráfico del propio proyecto PostgreSQL. En esta máquina está la aplicación de escritorio: una ventana, sin Apache y sin abrirse en el navegador. Muestra las bases y las tablas en un árbol, trae un editor de SQL y permite crear usuarios, hacer copias y revisar el servidor sin memorizar cada orden. Es libre. La instalación está en la sección siguiente.

**DBeaver.** Programa de escritorio para mirar y editar bases de varios tipos, PostgreSQL entre ellas. La edición Community es libre. Sirve para recorrer tablas, escribir consultas y ver los resultados en una cuadrícula.

**TablePlus.** Cliente nativo, con ventana propia, para Linux, macOS y Windows. Se usa para conectar, revisar tablas y lanzar SQL con una interfaz más simple. La versión gratuita tiene un límite de uso; la de pago lo quita.

**DataGrip.** El cliente de JetBrains, de pago. Es un editor de SQL con autocompletado y con las mismas ideas que sus otros entornos. También se conecta a otros motores, no solo a PostgreSQL.

**Aplicaciones externas.** Una web, un script o el programa de un celular también son clientes. No abren los archivos de `/var/lib/postgresql/16/main/`: usan una librería que habla con el servidor. Para conectar les hace falta el equipo (`localhost` si están en esta máquina), el puerto `5432`, el nombre de la base, el usuario y, si la conexión va por red, la contraseña del rol. En esta instalación la vía local sigue siendo `peer`, así que una aplicación que entre por el puerto necesita la clave creada con `ALTER USER`.

### `psql`

#### Crear una base de datos

Un servidor guarda varias bases. Cada proyecto suele tener la suya. Al instalar ya existen tres: `postgres` (a la que entra `psql` si no dices otra), `template1` y `template0`. Una base nueva es una copia de `template1`.

El nombre empieza por una letra y puede tener hasta 63 bytes. En este ejemplo se llama `store`.

Dentro de `psql`, con el prompt `postgres=#`:

```sql
CREATE DATABASE store;
```

El punto y coma cierra la orden. Si sale `CREATE DATABASE`, ya está creada. Para verla y entrar en ella:

```text
\l
\c store
```

`\l` lista las bases. `\c store` cambia a esa. El prompt pasa a `store=#`. Las órdenes SQL que escribas a partir de ahí ocurren dentro de `store`.

Lo mismo, desde la terminal, sin abrir `psql` antes. `createdb` es el programa que envía ese `CREATE DATABASE` por ti:

```bash
sudo -u postgres createdb store
sudo -u postgres psql store
```

La segunda línea abre `psql` ya dentro de `store`. Si la base ya existe, `createdb` responde que `store` está duplicada.

Lo mismo desde pgAdmin: clic derecho en el servidor `local` → **Create** → **Database…**. Los campos están en «Crear una base desde pgAdmin».

#### Comillas simples y dobles

La comilla simple guarda un valor de texto. La doble guarda un nombre (tabla, columna o base) y distingue mayúsculas.

```sql
SELECT * FROM clients WHERE name = 'Ann';
```

`'Ann'` es el texto que se compara. `clients` y `name` van sin comillas: PostgreSQL los guarda en minúsculas. `"clients"` es el mismo nombre. `"Clients"` es otro, porque las comillas dobles no pasan el nombre a minúsculas.

`"Ann"` no es el texto Ann. Es un nombre, y Postgres lo busca como tabla o columna.

Para meter una comilla simple dentro del valor se escribe dos veces: `'Ann''s order'`. Eso no es una comilla doble.

Fuente: [PostgreSQL 16 — Lexical Structure](https://www.postgresql.org/docs/16/sql-syntax-lexical.html), consultado 2026-12-10.


### pgAdmin 4

La que se usa aquí es la **aplicación de escritorio**. Se abre desde el menú, como cualquier programa. No hace falta Apache ni un sitio web.

#### Instalación

pgAdmin publica tres paquetes distintos. Conviene instalar solo el primero:

- `pgadmin4-desktop` abre una ventana en este equipo. Trae consigo `pgadmin4-server`, que es el programa de pgAdmin, no un servidor web.
- `pgadmin4` instala el escritorio y el modo web.
- `pgadmin4-web` es solo el modo web. Instala Apache y, al configurarlo, pide un correo y una contraseña. Esa cuenta sirve para entrar a pgAdmin en el navegador. No es el usuario de Linux ni el rol de PostgreSQL.

Nota: Si revisas la instalación de la web y pegas de una vez el bloque de la documentación se ejecutarán las tres instalaciones, porque en esta zsh una línea que empieza por `#` no se trata como comentario. Apache queda instalado y `setup-web.sh` se detiene pidiendo un correo. Se cancela quitando el modo web. La app de escritorio no pide ese correo.

Pop!\_OS 24.04 no aparece en la [página APT de pgAdmin](https://www.pgadmin.org/download/pgadmin-4-apt/), pero Ubuntu 24.04 (Noble Numbat) sí, desde la versión 8.7. La documentación dice que los comandos valen en derivadas que guardan esa base en `/etc/os-release`. El equipo de pgAdmin no prueba las derivadas, así que el primer paso es comprobar el nombre:

```bash
. /etc/os-release && echo ${UBUNTU_CODENAME:-$VERSION_CODENAME}
```

Tiene que imprimir `noble`. En esta máquina lo imprimió.

Luego se añade la clave, el repositorio y se instala solo el escritorio:

```bash
curl -fsS https://www.pgadmin.org/static/packages_pgadmin_org.pub | sudo gpg --dearmor --yes -o /etc/apt/keyrings/packages-pgadmin-org.gpg

sudo tee /etc/apt/sources.list.d/pgadmin4.sources > /dev/null <<EOF
Types: deb
URIs: https://ftp.postgresql.org/pub/pgadmin/pgadmin4/apt/$(. /etc/os-release && echo ${UBUNTU_CODENAME:-$VERSION_CODENAME})
Suites: pgadmin4
Components: main
Signed-By: /etc/apt/keyrings/packages-pgadmin-org.gpg
EOF

sudo rm -f /etc/apt/sources.list.d/pgadmin4.list
sudo apt update
sudo apt install pgadmin4-desktop
```

`apt update` debe mostrar una línea de `ftp.postgresql.org/pub/pgadmin/pgadmin4/apt/noble`. En esta máquina quedó instalada la **9.19**. Las actualizaciones llegan con el resto del sistema: `sudo apt update && sudo apt upgrade`.

El modo web se quitó con:

```bash
sudo apt remove pgadmin4-web pgadmin4
sudo apt autoremove
sudo systemctl disable --now apache2
```

Apache sigue en el disco, apagado y sin arranque al encender. La ventana de pgAdmin no lo usa.

Tampoco hace falta conservarlo. `pgadmin4-desktop` depende de `pgadmin4-server`, y ese pide Python y la librería cliente de PostgreSQL (`libpq5`). Apache no está en esa lista: lo pedía `pgadmin4-web`, que ya se quitó. `javascript-common` solo lo sugiere. Para borrarlo, y las librerías que se instalaron solo por él:

```bash
sudo apt remove apache2
sudo apt autoremove
```

#### Registrar el servidor local

Al abrir pgAdmin, **Servers** sale vacío. No falta ningún servidor: una instalación nueva no trae ninguno. Los «PostgreSQL 12» y «PostgreSQL 18» de un tutorial ya estaban registrados en el pgAdmin de ese curso. Aquí el motor es PostgreSQL 16 y hay que añadirlo a mano.

`ALTER USER` solo guarda la contraseña del rol `postgres`. No crea la entrada en el árbol. La contraseña es el texto que va entre las comillas; un espacio al final también cuenta.

pgAdmin entra por TCP, así que `peer` no aplica y el rol necesita contraseña. Si `postgres` no tiene una:

```bash
# Si olvidas la contraseña usa este mismo comando para reescribirla
sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'your_password';"
```

Si la ventana pide una contraseña maestra, es de pgAdmin: cifra en este equipo las claves de los servidores que registres. No es la de Linux ni la de PostgreSQL.

El panel de la izquierda es el **Object Explorer**. Si no se ve, el icono **Show/hide object explorer** de la barra lo muestra o lo oculta. **Servers** está ahí dentro. El registro se hace en ese panel:

1. Clic derecho en **Servers** → **Register** → **Server…**
2. Pestaña **General**, campo **Name:** `local`. Es solo la etiqueta dentro de pgAdmin.
3. Pestaña **Connection**:
   - **Host name/address:** `localhost`
   - **Port:** `5432`
   - **Maintenance database:** `postgres`
   - **Username:** `postgres`
   - **Password:** la contraseña del rol
   - Marcar **Save password** si no se quiere escribirla cada vez
4. **Save**.

#### Conectarse al servidor `local`

El servidor ya registrado sigue en el Object Explorer. Con el mismo icono **Show/hide object explorer** se abre el panel si estaba oculto.

1. Clic en `local`. Si pide contraseña, es la del rol `postgres`.
2. Si el clic derecho muestra **Disconnect from server**, la conexión ya está hecha. **Connect Server** solo sale cuando el servidor está desconectado.
3. Despliega `local`. Aparecen **Databases**, **Login/Group Roles** y **Tablespaces**. Dentro de **Databases** está la base `postgres`.
4. Clic derecho en `postgres` → **Query Tool** abre el editor para escribir SQL.

![[query-tool.png]]

## Módulo 4: Fundamentos de Bases de Datos

### Crear una base de datos

Con `local` conectado, en el Object Explorer: clic derecho en **local** → **Create** → **Database…**. pgAdmin abre un formulario y, al guardar, ejecuta un `CREATE DATABASE` como el de la terminal. La base nueva es una copia de `template1`.

1. Pestaña **General**, campo **Database:** el nombre, por ejemplo `store`. Empieza por una letra. **Owner** se queda en `postgres`, que es el rol con el que entraste.
2. Pestaña **Definition:** no hace falta cambiarla. **Template** vale `template1` y el resto hereda el idioma y la codificación de esa plantilla.
3. La pestaña **SQL** muestra la orden que se va a enviar. Sirve para comprobar el nombre antes de guardar.
4. **Save**.

La base aparece dentro de **Databases**, debajo de `local`. Si no sale, clic derecho en **Databases** → **Refresh…**. Si el nombre ya existe (porque se creó antes con `createdb`), pgAdmin avisa de que está duplicada y hay que elegir otro.

Para trabajar en ella: clic derecho en `store` → **Query Tool**. El editor queda abierto sobre esa base, igual que `\c store` en `psql`.

![[data-base.png]]

![[db-query.png]]

### Crear una tabla e insertar filas

Hay que estar dentro de `store`. En `psql` el prompt es `store=#`. En pgAdmin, el Query Tool es el que se abre con clic derecho en `store`.

`CREATE TABLE` crea la tabla. `INSERT INTO` mete filas en esa tabla. Se subraya la orden y se ejecuta con **Ejecutar script** o `F5`.

```sql
CREATE TABLE clients (
    id INTEGER, -- Columna id
    name VARCHAR(100), -- Columna name de 100 caracteres
    email VARCHAR(150) -- Columna email de 150 caracteres
);

INSERT INTO clients (id, name, email) VALUES
(1, 'John Smith', 'john@test.com'),
(2, 'Mary Guns', 'mary@test.com');
```

`'John Smith'` y los correos van entre comillas simples: son valores. `clients`, `id`, `name` y `email` son nombres.

Sin esquema en el nombre, PostgreSQL la guarda en `public`. Cada base nueva ya trae ese esquema, y en la instalación por defecto es el destino de un `CREATE TABLE` sin esquema. En el Object Explorer: `local` → **Databases** → `store` → **Schemas** → **public** → **Tables**. Ahí aparece `clients`. Las dos filas quedan dentro de esa tabla. Si no sale, clic derecho en **Tables** → **Refresh…**.

En `psql`, `\dt` la lista en el esquema `public`.

Si el editor estaba abierto sobre `postgres` y no sobre `store`, la tabla se crea en `postgres`, por el mismo camino **Schemas** → **public** → **Tables**, y no aparece dentro de `store`.

![[table.png]]

Nota: Para ejecutar una orden nueva, se subraya ese texto en el editor. El botón **Ejecutar script**, o `F5`, manda al servidor lo subrayado. Si no hay nada subrayado, corre el editor entero.

Fuente: [pgAdmin 4 — Query Tool Toolbar](https://www.pgadmin.org/docs/pgadmin4/latest/query_tool_toolbar.html), consultado 2026-12-10.

Fuente: [PostgreSQL 16 — Schemas, The Public Schema](https://www.postgresql.org/docs/16/ddl-schemas.html), consultado 2026-12-10.

### Tipos de datos

Antes de crear una tabla hay que decidir qué tipo de dato va en cada columna. El tipo limita qué se puede guardar ahí y qué operaciones se pueden hacer con esos datos.

#### Numéricos

- `INTEGER` (o `INT`): números enteros, sin decimales. Rango hasta unos 2 mil millones.
- `BIGINT`: enteros más grandes, para IDs que crecen mucho o cantidades grandes.
- `SMALLINT`: enteros pequeños, ocupa menos espacio.
- `NUMERIC(precisión, escala)` o `DECIMAL`: decimales exactos. Se usa para dinero, porque no pierde precisión.
- `REAL` y `DOUBLE PRECISION`: decimales aproximados (de punto flotante), más rápidos pero pueden tener pequeños errores de redondeo. No usar para dinero.
- `SERIAL` / `BIGSERIAL`: un entero que se autoincrementa solo. Útil para columnas `id`.

```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    stock INTEGER,
    price NUMERIC(10, 2)
);
```

`NUMERIC(10, 2)` significa hasta 10 dígitos en total, 2 de ellos después del punto decimal (por ejemplo `12345678.90`).

#### Texto

- `VARCHAR(n)`: texto con un límite máximo de `n` caracteres.
- `CHAR(n)`: texto de longitud fija; si escribes menos, rellena con espacios hasta `n`. Poco usado hoy en día.
- `TEXT`: texto sin límite de longitud. En PostgreSQL no hay penalización de rendimiento frente a `VARCHAR`, así que es común usar `TEXT` salvo que de verdad quieras poner un límite.

```sql
CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    body TEXT
);
```

#### Fecha y hora

- `DATE`: solo fecha (`2026-12-30`).
- `TIME`: solo hora (`14:30:00`).
- `TIMESTAMP`: fecha y hora juntas, sin zona horaria.
- `TIMESTAMPTZ` (`TIMESTAMP WITH TIME ZONE`): fecha y hora, guardando también la zona. Es la opción recomendada casi siempre, porque evita ambigüedades si el servidor o los clientes cambian de zona horaria.
- `INTERVAL`: una duración (`'2 days'`, `'3 hours'`), no un punto en el tiempo.

```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    starts_at TIMESTAMPTZ,
    duration INTERVAL
);

INSERT INTO events (starts_at, duration)
VALUES (now(), '2 hours');
```

`now()` devuelve la fecha y hora actual del servidor.

#### Boolean

- `BOOLEAN`: solo dos valores posibles, `TRUE` o `FALSE` (también acepta `'t'`/`'f'`, `1`/`0`, `'yes'`/`'no'` al insertar, pero PostgreSQL los normaliza a `TRUE`/`FALSE`).

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    is_active BOOLEAN DEFAULT TRUE
);
```

#### UUID

- `UUID`: un identificador único de 128 bits (`550e8400-e29b-41d4-a716-446655440000`). Se usa como alternativa a `SERIAL` cuando no quieres que los IDs sean predecibles o secuenciales (por ejemplo, para no revelar cuántos registros tienes, o para generar IDs desde varios servidores sin que choquen).

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE sessions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id INTEGER
);
```

`gen_random_uuid()` necesita la extensión `pgcrypto` (o `uuid-ossp` en versiones más viejas) para generar el valor automáticamente.

#### JSON y JSONB

Ambos guardan datos en formato JSON dentro de una sola columna, para cuando la forma del dato varía de una fila a otra.

- `JSON`: guarda el texto tal cual, respetando el orden original y los espacios. Se vuelve a leer y procesar cada vez que se consulta.
- `JSONB`: guarda el dato en un formato binario ya interpretado. Es más eficiente de consultar y permite crear índices sobre su contenido. Es la opción recomendada en casi todos los casos.

```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    attributes JSONB
);

INSERT INTO products (name, attributes)
VALUES ('Shirt', '{"color": "blue", "size": "M"}');

SELECT attributes->>'color' FROM products;
```

`->>` extrae un valor del JSON como texto.

#### Arrays

PostgreSQL permite que una columna guarde una **lista de valores** del mismo tipo, en vez de solo un valor.

```sql
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    tags TEXT[]
);

INSERT INTO posts (tags) VALUES
('{"sql", "postgres", "tutorial"}');

SELECT * FROM posts WHERE 'sql' = ANY(tags);
```

`TEXT[]` indica un array de texto. También se puede usar con `INTEGER[]`, `UUID[]`, etc.

#### Enums

Un `ENUM` define de antemano una lista cerrada de valores válidos para una columna, como una lista de opciones fijas.

```sql
CREATE TYPE order_status AS ENUM ('pending', 'shipped', 'delivered', 'cancelled');

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    status order_status DEFAULT 'pending'
);

INSERT INTO orders (status) VALUES ('shipped');
```

Si intentas insertar un valor que no está en la lista (por ejemplo `'lost'`), PostgreSQL rechaza la orden con un error.

### Claves primarias y foráneas

Estas claves son las que permiten **enlazar tablas entre sí**, en vez de repetir la misma información en todos lados. Es la idea central de que una base de datos sea "relacional".

#### Clave primaria (PRIMARY KEY)

Es la columna (o conjunto de columnas) que identifica **de forma única** a cada fila de una tabla. Dos filas nunca pueden tener el mismo valor de clave primaria, y ese valor no puede quedar vacío (`NULL`).

```sql
CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(150)
);
```

`id SERIAL PRIMARY KEY` hace dos cosas a la vez: `SERIAL` genera el número automáticamente al insertar, y `PRIMARY KEY` asegura que ese número sea único y obligatorio. PostgreSQL crea un índice automático sobre esa columna, lo que hace mucho más rápido buscar una fila por su `id`.

`id SERIAL PRIMARY KEY` hace dos cosas a la vez: `SERIAL` crea un contador automático que genera el número cuando no lo indicas tú, y `PRIMARY KEY` asegura que ese número sea único y obligatorio, venga de donde venga. PostgreSQL crea un índice automático sobre esa columna, lo que hace mucho más rápido buscar una fila por su `id`.

El uso normal es dejar que `SERIAL` se encargue del número:

```sql
INSERT INTO clients (name, email) VALUES ('Ana', 'ana@test.com');
INSERT INTO clients (name, email) VALUES ('Luis', 'luis@test.com');
```

Como no se menciona `id`, cada fila recibe el siguiente número de la secuencia (`1`, `2`, ...) sin que tengas que pensarlo.

Pero `PRIMARY KEY` sigue vigilando la unicidad aunque no uses `SERIAL` para ese insert. Si fuerzas un `id` manualmente y repites un valor que ya existe:

```sql
INSERT INTO clients (id, name, email) VALUES (1, 'Ana', 'ana@test.com');
INSERT INTO clients (id, name, email) VALUES (1, 'Luis', 'luis@test.com');
```

La segunda falla, porque el `1` ya está en uso.

Otro ejemplo:

```sql
DROP TABLE users;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL
);

SELECT * FROM users;

--- Usando GENERATED ALWAYS
CREATE TABLE products (
	id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	name TEXT NOT NULL
);
```

##### `SERIAL` vs `GENERATED ALWAYS AS IDENTITY`

Las dos sirven para lo mismo: generar el número de `id` automáticamente. La diferencia está en cómo lo hacen por debajo y qué tan estricto es el control.

`SERIAL` es en realidad un atajo. Cuando escribes `id SERIAL PRIMARY KEY`, PostgreSQL crea una secuencia aparte y la pone como **valor por defecto** (`DEFAULT`) de la columna. Por ser un simple valor por defecto, nada impide que insertes un número a mano, como viste en el ejemplo anterior.

`GENERATED ALWAYS AS IDENTITY` es el estándar SQL moderno para la misma idea, pero con una diferencia importante: con `ALWAYS`, PostgreSQL **rechaza** que insertes un valor manual en esa columna, salvo que lo fuerces explícitamente con `OVERRIDING SYSTEM VALUE`.

```sql
CREATE TABLE products (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL
);

-- Esto falla, porque ALWAYS no deja insertar el id a mano:
INSERT INTO products (id, name) VALUES (1, 'Mouse');

-- Esto sí funciona, PostgreSQL asigna el número solo:
INSERT INTO products (name) VALUES ('Mouse');
```

Si quieres el mismo comportamiento flexible de `SERIAL` (permitir un valor manual sin forzar nada), existe también `GENERATED BY DEFAULT AS IDENTITY`, que se comporta como `SERIAL` pero con la sintaxis moderna.

En resumen:

|              | `SERIAL`   | `GENERATED ALWAYS AS IDENTITY` |
|--------------|------------------------------|----|
| Estándar SQL | No (es propio de PostgreSQL) | Sí |
| Permite insertar un `id` manual | Sí, sin avisos | No, a menos que se use `OVERRIDING SYSTEM VALUE` |
| Recomendación actual | Uso histórico, sigue funcionando | Preferido en PostgreSQL 10+ |

Fuente: [PostgreSQL 16 — Identity Columns](https://www.postgresql.org/docs/16/ddl-identity-columns.html), consultado 2026-12-30.

#### Clave foránea (FOREIGN KEY)

Es una columna en una tabla que **apunta a la clave primaria de otra tabla**. Así es como se enlazan dos tablas: en vez de repetir el nombre del cliente en cada pedido, el pedido solo guarda el `id` del cliente.

```sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    client_id INTEGER REFERENCES clients(id),
    total NUMERIC(10, 2)
);
```

`client_id INTEGER REFERENCES clients(id)` dice: esta columna guarda un número que debe existir como `id` en la tabla `clients`. Esto se llama una **relación uno a muchos**: un cliente puede tener muchos pedidos, pero cada pedido pertenece a un solo cliente.

Si intentas insertar un pedido con un `client_id` que no existe en `clients`:

```sql
INSERT INTO orders (client_id, total) VALUES (999, 50.00);
```

PostgreSQL lo rechaza con un error, porque `999` no es un `id` real de la tabla `clients`. Esto se llama **integridad referencial**: la base de datos no deja que se rompa el enlace entre las tablas.

También:

```sql
CREATE TABLE orders (
	id SERIAL PRIMARY KEY,
	total NUMERIC(10, 2) NOT NULL,
	user_id INT NOT NULL,
	CONSTRAINT fk_user
		FOREIGN KEY (user_id)
		REFERENCES users(id)
)

SELECT * FROM orders;
```

##### `REFERENCES` vs `CONSTRAINT ... FOREIGN KEY`

No son dos formas distintas de hacer una clave foránea: **son la misma restricción, escrita con dos sintaxis diferentes.**

`client_id INTEGER REFERENCES clients(id)` es la **sintaxis abreviada**: se escribe pegada a la columna, al momento de definirla. Es más corta de escribir, pero PostgreSQL le pone un nombre automático a la restricción por debajo (algo como `orders_client_id_fkey`), que tú no eliges.

`CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id)` es la **sintaxis completa**: se escribe como una línea aparte dentro del `CREATE TABLE`, después de todas las columnas. La ventaja es que tú decides el nombre de la restricción (`fk_user`), en vez de que PostgreSQL invente uno.

```sql
-- Abreviada: PostgreSQL pone el nombre solo
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    client_id INTEGER REFERENCES clients(id),
    total NUMERIC(10, 2)
);

-- Completa: el nombre lo elige quien escribe la tabla
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    total NUMERIC(10, 2) NOT NULL,
    user_id INT NOT NULL,
    CONSTRAINT fk_user
        FOREIGN KEY (user_id)
        REFERENCES users(id)
);
```

Por qué importa el nombre: para **borrar o modificar** la restricción más adelante hace falta su nombre exacto.

```sql
ALTER TABLE orders DROP CONSTRAINT fk_user;
```

Con la sintaxis abreviada, primero habría que averiguar cómo se llamó automáticamente (por ejemplo con `\d orders` en `psql`). Con `CONSTRAINT fk_user`, ya se sabe de antemano.

La sintaxis completa también es obligatoria cuando la clave foránea depende de **varias columnas a la vez** (una clave compuesta), algo que la sintaxis abreviada no permite escribir.

En resumen:

|              | `REFERENCES` (abreviada)   | `CONSTRAINT ... FOREIGN KEY` (completa) |
|--------------|------------------------------|----|
| Dónde se escribe | Pegada a la columna | Aparte, al final del `CREATE TABLE` |
| Nombre de la restricción | Automático, elegido por PostgreSQL | Elegido por quien escribe la tabla |
| Claves compuestas (varias columnas) | No admite | Sí admite |
| Cuándo conviene | Tablas simples, prototipos rápidos | Tablas donde luego se necesitará referenciar la restricción por nombre |

Fuente: [PostgreSQL 16 — Foreign Keys](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-FK), consultado 2026-12-30.

#### Qué pasa al borrar una fila referenciada

Por defecto, si intentas borrar un cliente que ya tiene pedidos asociados, PostgreSQL lo impide:

```sql
DELETE FROM clients WHERE id = 1;
-- ERROR: update or delete on table "clients" violates foreign key constraint
```

Se puede cambiar ese comportamiento al crear la clave foránea:

```sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    total NUMERIC(10, 2)
);
```

- `ON DELETE CASCADE`: si se borra el cliente, se borran automáticamente todos sus pedidos.
- `ON DELETE SET NULL`: si se borra el cliente, `client_id` pasa a `NULL` en sus pedidos (el pedido queda, pero sin cliente).
- Sin ninguna de las dos (el valor por defecto, `NO ACTION`): no deja borrar el cliente mientras tenga pedidos.

Este diagrama muestra cómo `client_id` en `orders` enlaza con `id` en `clients`:

```mermaid
erDiagram
    clients ||--o{ orders : "places"

    clients {
        int id PK
        varchar name
        varchar email
    }

    orders {
        int id PK
        int client_id FK
        numeric total
    }
```

Cómo leerlo:

- **`clients { int id PK ... }`**: dentro de las llaves van las columnas de la tabla. `PK` marca la clave primaria, `FK` marca la clave foránea.
- **`clients ||--o{ orders : "places"`**: esta línea es la relación entre las dos tablas.
    - `||` (del lado de `clients`): significa "exactamente uno". Un pedido pertenece a **un solo** cliente.
    - `o{` (del lado de `orders`): significa "cero o muchos". Un cliente puede tener **cero o varios** pedidos.
    - `"places"` es solo una etiqueta para describir la relación (el cliente "realiza" pedidos).

Esto representa la relación **uno a muchos** de la que hablamos: un cliente → muchos pedidos, un pedido → un solo cliente.

#### Cuándo se usan

- La clave primaria se define **siempre** al crear una tabla: toda tabla debería tener una, aunque sea solo para poder identificar y actualizar filas concretas más adelante.
- La clave foránea se usa **cuando una tabla depende de otra**, es decir, cuando sus filas no tienen sentido sin una fila de la otra tabla (un pedido sin cliente, una fila `products` sin la tabla `categories` a la que pertenece, etc.).

Fuente: [PostgreSQL 16 — Constraints: Primary Keys](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-PRIMARY-KEYS), [PostgreSQL 16 — Constraints: Foreign Keys](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-FK), consultado 2026-12-30.

## Módulo 5: Lenguaje SQL - Nivel Básico

### `CREATE DATABASE`

La creación de una base ya se vio en el **Módulo 4: Fundamentos de Bases de Datos → Crear una base de datos**, usando el clic derecho en pgAdmin (**Create → Database…**), como se ve en la imagen de esa sección. [[postgreSQL#Módulo 4 Fundamentos de Bases de Datos#Crear una base de datos]]

Esa misma acción se puede hacer escribiendo el comando SQL directamente, sin pasar por el formulario gráfico:

```sql
CREATE DATABASE online_store;
```

Para ejecutarlo hace falta estar conectado al servidor (`local`), pero **no** hace falta tener ninguna base en particular seleccionada: `CREATE DATABASE` se ejecuta desde cualquier Query Tool abierto sobre ese servidor (por ejemplo, el de `postgres`).

Una vez creada, aparece en el árbol dentro de **Databases**. Para empezar a trabajar en ella: clic derecho sobre `online_store` → **Query Tool**. A partir de ahí, todo lo que seleccionemos, insertemos o creemos (tablas, filas) ocurre dentro de `online_store`.

---

### `CREATE TABLE`

La sintaxis base ya se explicó en el **Módulo 4 → Crear una tabla e insertar filas** y en **Claves primarias y foráneas**. Aquí se agregan opciones nuevas que no se habían usado todavía.

```sql
CREATE TABLE users (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    age INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Lo nuevo aquí:

- `NOT NULL`: obliga a que la columna siempre tenga un valor. No se puede dejar vacía al insertar.
- `UNIQUE`: no permite valores repetidos en esa columna entre distintas filas (similar a `PRIMARY KEY`, pero sin ser la clave principal de la tabla, y sí se permite `NULL` salvo que también se combine con `NOT NULL`).
- `VARCHAR(n)`: texto con un límite máximo de caracteres (ver **Tipos de datos → Texto**).
- `TIMESTAMP DEFAULT CURRENT_TIMESTAMP`: guarda fecha y hora, y si no se indica un valor al insertar, PostgreSQL usa automáticamente la fecha y hora del momento de la inserción.

---

### `INSERT`

Con `id GENERATED ALWAYS AS IDENTITY` (ver **Claves primarias y foráneas → `SERIAL` vs `GENERATED ALWAYS AS IDENTITY`**) y `created_at DEFAULT CURRENT_TIMESTAMP`, ninguna de esas dos columnas necesita que se le pase un valor manualmente: PostgreSQL las completa solo.

```sql
-- Insertar un solo registro
INSERT INTO users (name, email, age)
VALUES ('Ana Torres', 'ana@test.com', 28);

-- Insertar varios registros a la vez
INSERT INTO users (name, email, age) VALUES
('Luis Pérez', 'luis@test.com', 34),
('Mary Guns', 'mary@test.com', 22);
```

`id` y `created_at` no aparecen en ninguna de las dos órdenes, y aun así cada fila los recibe automáticamente.

#### Qué pasa si se repite un `INSERT` con datos únicos ya existentes

Si se vuelve a ejecutar (subrayar y correr de nuevo) el mismo `INSERT` con el mismo `email`, falla, porque `email` es `UNIQUE`:

```sql
INSERT INTO users (name, email, age)
VALUES ('Ana Torres', 'ana@test.com', 28);
-- ERROR: duplicate key value violates unique constraint "users_email_key"
```

Esto no es un error que "arregle Postgres", sino una señal de que esa fila ya existe. Las opciones normales son:

1. **Cambiar el dato repetido**, por ejemplo usar otro `email`, si en verdad se trata de una persona distinta.
2. **Actualizar la fila existente** con `UPDATE` (ver la sección siguiente), si lo que cambió es algún otro dato de esa misma persona.
3. **Borrar la fila existente y volver a insertarla**, con `DELETE` + `INSERT`, solo si de verdad se quiere reemplazarla entera.

> La opción 3 (borrar y volver a crear) es poco común en la práctica: pierde el `id` original de la fila (se genera uno nuevo) y puede romper referencias si otra tabla tenía una clave foránea apuntando a ese `id`. Normalmente conviene más un `UPDATE`, salvo que realmente quieras empezar esa fila desde cero.

---

### `SELECT`

Trae datos de una tabla. El asterisco (`*`) trae **todas** las columnas:

```sql
SELECT * FROM users;
```

| id | name | email | age | created_at |
|---|---|---|---|---|
| 1 | Ana Torres | ana@test.com | 28 | 2027-01-02 10:15:00 |
| 2 | Luis Pérez | luis@test.com | 34 | 2027-01-02 10:15:01 |
| 3 | Mary Guns | mary@test.com | 22 | 2027-01-02 10:15:01 |

También se puede pedir solo algunas columnas, nombrándolas separadas por coma, en vez de usar `*`:

```sql
-- Solo una columna
SELECT name FROM users;

-- Varias columnas
SELECT name, email FROM users;
```

| name | email |
|---|---|
| Ana Torres | ana@test.com |
| Luis Pérez | luis@test.com |
| Mary Guns | mary@test.com |

#### `WHERE`

Filtra: solo devuelve las filas que cumplen una condición, en vez de todas.

```sql
-- Usuarios mayores de 25 años
SELECT name, age FROM users WHERE age > 25;
```

| name | age |
|---|---|
| Ana Torres | 28 |
| Luis Pérez | 34 |

```sql
-- Un usuario específico por su email
SELECT * FROM users WHERE email = 'mary@test.com';
```

| id | name | email | age | created_at |
|---|---|---|---|---|
| 3 | Mary Guns | mary@test.com | 22 | 2027-01-02 10:15:01 |

#### `ORDER BY`

Ordena el resultado. `DESC` es de mayor a menor; sin nada (o con `ASC`) es de menor a mayor.

```sql
-- De mayor a menor edad
SELECT name, age FROM users ORDER BY age DESC;
```

| name | age |
|---|---|
| Luis Pérez | 34 |
| Ana Torres | 28 |
| Mary Guns | 22 |

#### `LIMIT`

Corta el resultado a un número máximo de filas. Útil junto con `ORDER BY`, por ejemplo para "el más reciente" o "el top 3".

```sql
-- Solo el usuario de mayor edad
SELECT name, age FROM users ORDER BY age DESC LIMIT 1;
```

| name | age |
|---|---|
| Luis Pérez | 34 |

---

### `UPDATE`

Cambia los valores de filas que ya existen. Lleva la misma cláusula `WHERE` que `SELECT`, y es igual de importante: **sin `WHERE`, el `UPDATE` afecta a todas las filas de la tabla.**

```sql
-- Actualizar una sola fila, usando el id
UPDATE users
SET
    age = 29,
    email = 'ana.torres@test.com'
WHERE id = 1;
```

Antes de correr un `UPDATE`, conviene correr primero un `SELECT` con el mismo `WHERE`, para confirmar exactamente qué filas se van a tocar:

```sql
-- 1. Ver qué se va a actualizar
SELECT * FROM users WHERE id = 1;

-- 2. Si es lo correcto, recién ahí actualizar
UPDATE users
SET
    age = 29,
    email = 'ana.torres@test.com'
WHERE id = 1;
```

Ejemplo actualizando **varias filas a la vez**: sumar un año a la edad de todos los usuarios.

```sql
-- 1. Ver a quiénes afectaría (sin WHERE, afecta a toda la tabla)
SELECT id, name, age, age + 1 AS new_age FROM users;

-- 2. Aplicar el cambio
UPDATE users
SET age = age + 1;
```

`age + 1 AS new_age` en el `SELECT` no cambia nada todavía: solo muestra, en una columna calculada (`new_age`), cuál sería la edad nueva, para revisarla antes de confirmar el `UPDATE` real.

---

### `DELETE`

Borra filas. Igual que `UPDATE`, **sin `WHERE` borra todas las filas de la tabla** (aunque la tabla en sí sigue existiendo, solo queda vacía).

```sql
-- Borrar un usuario puntual
DELETE FROM users WHERE id = 3;

-- Borrar por una condición, por ejemplo menores de 18 años
DELETE FROM users WHERE age < 18;
```

Igual que con `UPDATE`, conviene revisar antes con `SELECT` y el mismo `WHERE`:

```sql
-- 1. Ver qué se va a borrar
SELECT * FROM users WHERE age < 18;

-- 2. Si es correcto, borrar
DELETE FROM users WHERE age < 18;
```

Borrar **todas las filas**, sin `WHERE` (la tabla queda vacía, pero sigue existiendo):

```sql
DELETE FROM users;
```

Borrar la **tabla entera** (estructura y datos, como se vio en el Módulo 4):

```sql
DROP TABLE users;
```

`DELETE FROM users;` y `DROP TABLE users;` no son lo mismo: el primero vacía la tabla, el segundo la elimina por completo, junto con sus columnas y restricciones (`PRIMARY KEY`, `UNIQUE`, etc.).