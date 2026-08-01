# Electronic Voting System

A multithreaded client-server desktop application for real-time voting and 
polling, built in Python with a custom TCP-based protocol.

## Screenshots
[Add 1-2 screenshots of the CustomTkinter UI: login screen, poll dashboard]

## Features

- User registration and login with role-based access (`USER` / `ADMIN`)
- Poll creation, editing, deletion, opening/closing, and expiration
- Real-time broadcast of poll events (create, vote, edit, delete, status 
  change) to all connected clients
- Automatic closing of expired polls via a background thread
- Per-client rate limiting (20 requests/second)

## Tech Stack

- **Language**: Python
- **UI**: CustomTkinter / Tkinter
- **Networking**: raw TCP sockets, custom length-prefixed JSON protocol
- **Persistence**: JSON files (users, polls, vote history)
- **Security**: SHA-256 password hashing with legacy plaintext migration

## Architecture

- `server.py` — multithreaded TCP server (one thread per client + expiry checker)
- `client.py` — CustomTkinter application and screen navigation
- `screens/` — UI, socket handling, and data management modules
- Client-server communication uses UUID-tagged requests matched to responses 
  via `threading.Event`

## Setup

1. Run `python server.py` to start the server
2. Run `python client.py` on each client machine (update server IP/port if 
   running across machines)

## What I'd Improve

- Move from JSON file storage to a proper database (SQLite at minimum) for 
  concurrent write safety
- Add TLS to the TCP connection for real-world use
