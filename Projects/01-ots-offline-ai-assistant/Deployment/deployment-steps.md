# OTS AI Assistant – Deployment Steps

## 1. Deployment Overview

The OTS AI Assistant is hosted locally using Docker Compose and made publicly accessible through **Cloudflare Quick Tunnel**.

This approach provides free external access without purchasing cloud infrastructure or a domain.

**Deployment approach:** Local Docker deployment + Cloudflare Tunnel

**Hosting cost:** Free

**Public access:** Temporary `trycloudflare.com` URL

**Important:** This is a local-hosted deployment with public access through Cloudflare Tunnel. It is not a permanent cloud-hosted deployment.

---

## 2. Prerequisites

Ensure the following are available:

- Windows 11 machine
- Docker Desktop installed and running
- OTS application source code
- Docker Compose configuration
- Ollama installed with the required local models
- Cloudflared installed on Windows
- Active internet connection

## 3. Step-by-Step Deployment

### Step 1: Start Docker Desktop

1. Open Docker Desktop.
2. Wait until Docker Engine is running.
3. Verify Docker availability:

```cmd
docker info
```

### Step 2: Start OTS Application Containers

Open Command Prompt or PowerShell in the OTS project directory.

Start all application services:

```cmd
docker compose up -d
```

Check container status:

```cmd
docker compose ps
```

Verify that the required services are running:

| Service    |  Port | Purpose             |
| ---------- | ----: | ------------------- |
| Streamlit  |  8501 | Frontend            |
| FastAPI    |  8000 | Backend API         |
| Qdrant     |  6333 | Vector database     |
| PostgreSQL |  5432 | Relational database |
| Ollama     | 11434 | Local LLM inference |

### Step 3: Verify Local Application

Open the following URL in your browser:

```text
http://localhost:8501
```

Verify:

- OTS login page loads successfully.
- Login functionality works.
- Document question answering works.
- Approved-document retrieval works.
- Fallback response works when information is unavailable.

Do not proceed until the local application works correctly.

### Step 4: Start Cloudflare Quick Tunnel

Open a separate Command Prompt window.

Execute:

```cmd
cloudflared.exe tunnel --protocol http2 --url http://localhost:8501
```

Cloudflare will establish a tunnel between your local Streamlit application and its network.

Wait until the terminal displays:

```text
Your quick Tunnel has been created!
Visit it at:
https://<random-name>.trycloudflare.com
```

### Step 5: Verify Public Application Access

1. Copy the generated `trycloudflare.com` URL.
2. Open a new browser window or an incognito window.
3. Visit the generated public URL.
4. Verify that the OTS login page loads.
5. Test login and document question answering.
6. Confirm that the application works through the public URL.

### Step 6: Share Application with Recruiters

Share the newly generated public URL with recruiters for live demonstrations.

**Important:** The URL is temporary and may change whenever a new Quick Tunnel is created.

---

## 4. Architecture and Request Flow

```text
Recruiter Browser
       |
       | HTTPS Request
       v
Cloudflare Network
       |
       | Cloudflare Tunnel
       | HTTP/2 over TCP
       v
Windows Host Machine
       |
       | cloudflared
       |
       v
localhost:8501
       |
       v
Streamlit Frontend
       |
       v
FastAPI Backend
       |
       +------ Qdrant Vector Database
       |
       +------ PostgreSQL Database
       |
       +------ Ollama Local LLM
```

## 5. Important Deployment Notes

### Application Availability

The public application is accessible only while:

- Windows PC is powered ON.
- Internet connection is available.
- Docker Desktop is running.
- OTS application containers are running.
- Cloudflare Quick Tunnel process is running.

### Public URL Behaviour

| Scenario                  | Expected Behaviour       |
| ------------------------- | ------------------------ |
| Quick Tunnel running      | Public URL accessible    |
| Quick Tunnel stopped      | Public URL unavailable   |
| New Quick Tunnel started  | New random URL generated |
| Docker containers stopped | Application unavailable  |
| Windows PC switched OFF   | Application unavailable  |

### Security Considerations

- Only expose the Streamlit frontend through Cloudflare Tunnel.
- Do not expose PostgreSQL, Qdrant, FastAPI or Ollama directly.
- Ensure application authentication and authorization are enabled.
- Use only non-confidential documents for recruiter demonstrations.
- Never share Cloudflare Tunnel tokens.
- Keep application dependencies and software updated.

---

## 6. Interview Demonstration Checklist

Before every interview:

- [ ] Start Docker Desktop.
- [ ] Start OTS application containers.
- [ ] Verify containers using `docker compose ps`.
- [ ] Open `http://localhost:8501`.
- [ ] Test the login functionality.
- [ ] Test document question answering.
- [ ] Start Cloudflare Quick Tunnel using HTTP/2.
- [ ] Copy the newly generated public URL.
- [ ] Test the URL in an incognito browser.
- [ ] Share the working URL with the recruiter.

---

## 7. Technologies Used

- Docker and Docker Compose
- Streamlit
- FastAPI
- PostgreSQL
- Qdrant
- Ollama
- Cloudflare Tunnel
- HTTP/2 over TCP

**Deployment Outcome:** The locally containerized OTS AI Assistant can be accessed remotely through a temporary public URL without purchasing cloud hosting or opening inbound firewall ports.
