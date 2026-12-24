# Library Management: GKE learning project

Three independent FastAPI services share one PostgreSQL database. The borrow
service checks the book and member using their HTTP APIs, then changes the
available copy count and borrowing record together in one database transaction.
Returning a book restores its copy count. Concurrent requests and replicas are
safe for these operations.

This is a learning example, not a production security design: it has no
authentication, authorization, TLS configuration, migrations, or backups. The
borrow service writes to the shared `books` table; this is intentional for the
shared-database exercise, not strict database-per-service isolation. Email is
stored as a string and must be unique; its format is not validated.

## Configuration

Each service requires `DB_HOST`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`.
`DB_PORT` defaults to `5432`. The borrow service also requires
`BOOK_SERVICE_URL` and `MEMBER_SERVICE_URL`, for example
`http://book-service:8001` and `http://member-service:8002` on a container
network. These are service base URLs without paths. Use Kubernetes Service DNS
names when deploying; do not use localhost for communication between pods.

At startup each service creates its own table, with a PostgreSQL advisory lock
to coordinate concurrent startups. PostgreSQL must allow the configured user to
create tables. Startup retries connection failures 15 times, then exits so an
orchestrator can restart it. Connections are checked when reused. `/health`
checks the database and returns HTTP 503 when it is unavailable; it does not
check the other services. `/docs` provides Swagger UI.

## Run with Docker Compose

From this directory in PowerShell, with Docker Desktop running:

```powershell
$env:DB_PASSWORD = "library-local-password"
docker compose up --build -d --wait
docker compose ps
```

The password is an example for local practice. Use a secret management
solution for real deployments. Compose creates a PostgreSQL volume that
persists across `docker compose down` and restarts. PostgreSQL initializes its
password only when the volume is first created; keep using the same password
for an existing volume.

Open [book Swagger UI](http://127.0.0.1:18001/docs),
[member Swagger UI](http://127.0.0.1:18002/docs), and
[borrow Swagger UI](http://127.0.0.1:18003/docs). Compose publishes these
ports only on localhost. To change them, set `BOOK_PORT`, `MEMBER_PORT`, or
`BORROW_PORT` in PowerShell before starting Compose. The services still
communicate over the Docker network using ports 8001-8003. PostgreSQL is not
published to the host.

Run the integration tests with any installed Python 3 interpreter:

```powershell
$env:TEST_BOOK_URL = "http://127.0.0.1:18001"
$env:TEST_MEMBER_URL = "http://127.0.0.1:18002"
$env:TEST_BORROW_URL = "http://127.0.0.1:18003"
python -m unittest discover -s .\tests -v
```

Tests create records in the database. Change the test URLs if you changed the
published ports. To inspect logs or stop the stack:

```powershell
docker compose logs borrow-service
docker compose down
```

`docker compose down` preserves database data. `docker compose down --volumes`
also deletes the database volume and its data; use it only if you intend to
remove that data.

## Run locally with Python

The commands below use PowerShell, Python 3.12, and Docker. Run them from this
directory. Choose different host ports if `5432` or `8001`-`8003` are occupied;
update the URLs and `DB_PORT` accordingly.

1. Start PostgreSQL on a Docker network:

   ```powershell
   docker network create library-network
   docker run -d --name library-db --network library-network `
     -e POSTGRES_DB=library -e POSTGRES_USER=library `
     -e POSTGRES_PASSWORD=library-local-password `
     -p 127.0.0.1:5432:5432 postgres:16
   ```

   The password is only an example for local practice. Use secrets for real
   deployments. Do not rely on the database surviving container removal;
   configure persistent storage if the data needs to be retained.

2. Create a Python 3.12 virtual environment and install the dependencies:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python -m pip install -r .\services\book-service\requirements.txt
   .\.venv\Scripts\python -m pip install -r .\services\member-service\requirements.txt
   .\.venv\Scripts\python -m pip install -r .\services\borrow-service\requirements.txt
   ```

3. Open **three PowerShell terminals**, each in this directory. In **each**
   terminal set the database configuration:

   ```powershell
   $env:DB_HOST = "127.0.0.1"
   $env:DB_PORT = "5432"
   $env:DB_NAME = "library"
   $env:DB_USER = "library"
   $env:DB_PASSWORD = "library-local-password"
   ```

   Run one service per terminal:

   ```powershell
   # Terminal 1
   .\.venv\Scripts\python -m uvicorn app:app --app-dir .\services\book-service --host 127.0.0.1 --port 8001
   ```

   ```powershell
   # Terminal 2
   .\.venv\Scripts\python -m uvicorn app:app --app-dir .\services\member-service --host 127.0.0.1 --port 8002
   ```

   ```powershell
   # Terminal 3
   $env:BOOK_SERVICE_URL = "http://127.0.0.1:8001"
   $env:MEMBER_SERVICE_URL = "http://127.0.0.1:8002"
   .\.venv\Scripts\python -m uvicorn app:app --app-dir .\services\borrow-service --host 127.0.0.1 --port 8003
   ```

   Stop each service with Ctrl+C. Start the book and member services before
   making borrow requests.

## Test the APIs

Open [book Swagger UI](http://127.0.0.1:8001/docs),
[member Swagger UI](http://127.0.0.1:8002/docs), and
[borrow Swagger UI](http://127.0.0.1:8003/docs). In Swagger, select an endpoint,
click **Try it out**, enter the JSON, and click **Execute**:

1. `POST /books`: `{"title":"Cloud Basics","author":"A. Author","available_copies":1}`
2. `POST /members`: `{"name":"Sam","email":"sam@example.com"}`
3. Use their returned IDs in `POST /borrow`: `{"book_id":1,"member_id":1}`.
   The response contains the borrow ID, timestamp, and `borrowed` status.
4. `GET /books/1` now shows zero available copies. A second borrow of that
   single copy returns HTTP 409; a nonexistent book or member returns 404.
5. `GET /borrow/1` retrieves the transaction. `POST /return` with
   `{"borrow_id":1}` returns it. The book has one available copy again; a
   duplicate return returns 409. Replace example IDs with actual returned IDs.

The successful borrow demonstrates communication between the services.
Stopping the book or member service before borrowing should produce HTTP 503
rather than a successful transaction.

With all services running, an optional integration test checks concurrent
borrows and returns, missing resources, and invalid input:

```powershell
.\.venv\Scripts\python -m unittest discover -s .\tests -v
```

The test creates records in the configured database. Override `TEST_BOOK_URL`,
`TEST_MEMBER_URL`, and `TEST_BORROW_URL` if the services use different URLs.

## Build and run containers

Stop any locally running Python services first so the host ports are free. Use
the same PostgreSQL container and Docker network created above:

```powershell
docker build -t library-book:local .\services\book-service
docker build -t library-member:local .\services\member-service
docker build -t library-borrow:local .\services\borrow-service

docker run -d --name library-book --network library-network -p 127.0.0.1:8001:8001 `
  -e DB_HOST=library-db -e DB_PORT=5432 -e DB_NAME=library `
  -e DB_USER=library -e DB_PASSWORD=library-local-password library-book:local
docker run -d --name library-member --network library-network -p 127.0.0.1:8002:8002 `
  -e DB_HOST=library-db -e DB_PORT=5432 -e DB_NAME=library `
  -e DB_USER=library -e DB_PASSWORD=library-local-password library-member:local
docker run -d --name library-borrow --network library-network -p 127.0.0.1:8003:8003 `
  -e DB_HOST=library-db -e DB_PORT=5432 -e DB_NAME=library `
  -e DB_USER=library -e DB_PASSWORD=library-local-password `
  -e BOOK_SERVICE_URL=http://library-book:8001 `
  -e MEMBER_SERVICE_URL=http://library-member:8002 library-borrow:local
```

After startup, check health and repeat the Swagger tests:

```powershell
Invoke-RestMethod http://127.0.0.1:8001/health
Invoke-RestMethod http://127.0.0.1:8002/health
Invoke-RestMethod http://127.0.0.1:8003/health
```

If a container fails to start, inspect it with `docker logs library-book`,
`docker logs library-member`, or `docker logs library-borrow`. To stop and
remove only the example containers and network:

```powershell
docker rm -f library-borrow library-member library-book library-db
docker network rm library-network
```
