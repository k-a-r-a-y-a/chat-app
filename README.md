# Multi-Room Chat Application

A real-time, multi-room chat application built with FastAPI, Redis Pub/Sub, and WebSockets, fully containerized with Docker.

## Features

- **Real-time messaging** - Instant message delivery using WebSockets
- **Multiple chat rooms** - Create or join any room dynamically
- **User presence tracking** - See who's online in each room
- **Join/leave notifications** - Automatic system messages when users enter/exit
- **Horizontal scaling ready** - Multiple server instances can run simultaneously using Redis Pub/Sub
- **Type-safe** - Full Python type hints and validation with Pydantic
- **Docker native** - Easy deployment with Docker Compose

## Architecture
Browser (WebSocket Client)
↓
FastAPI Server (WebSocket Handler)
↓
Redis (Pub/Sub + Presence Tracking)
↓
Broadcast to All Connected Clients


### Components

- **FastAPI** - Async web framework handling WebSocket connections
- **Redis** - Message broker for Pub/Sub and real-time presence tracking
- **WebSockets** - Bi-directional real-time communication
- **Docker Compose** - Multi-container orchestration

## Prerequisites

- **Docker** (version 20.10+)
- **Docker Compose** (version 2.0+)
- **Git** (optional, for cloning)

## Quick Start

1. Clone or create the project
2. Build and run with Docker Compose
3. Access the chat application
4. Open multiple browser tabs and navigate to:
````
http://localhost:8000
````
## Project Structure
````
my-chat-app/
├── app/
│   ├── __init__.py
│   ├── connection_manager.py    # WebSocket connection management
│   ├── main.py                   # FastAPI application entry point
│   ├── models.py                 # Pydantic data models
│   ├── pubsub.py                 # Redis Pub/Sub integration
│   └── static/
│       └── index.html            # Frontend
├── compose.yaml                  # Docker Compose configuration
├── Dockerfile                    # Container build instructions
├── requirements.txt              # Python dependencies
├── .dockerignore                 
└── README.md                     
