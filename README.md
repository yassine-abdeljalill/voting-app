# Voting System

A real-time, desktop-based voting and polling application built with Python, featuring a client-server architecture and a modern UI.

## Features

- **Real-time Updates**: Live broadcasting of poll creation, voting, and status changes.
- **Role-based Access**: Separate dashboards for Users (Voters) and Administrators.
- **Poll Management**: Admins can create, edit, close, and delete polls.
- **Secure Authentication**: Password hashing and role verification.
- **Persistence**: Data is stored locally in JSON format for easy management.

## Project Structure

- `server.py`: The heart of the system, handling socket connections and message routing.
- `client.py`: The main entry point for the graphical user interface.
- `screens/`: Contains all UI components and logic (Login, Dashboard, Poll List, etc.).
- `data/`: Local storage for users, polls, and voting history.

## Getting Started

### Prerequisites

- Python 3.x
- `customtkinter` (for the modern UI)

### Installation

```bash
pip install customtkinter
```

### Running the Application

1.  **Start the Server**:
    ```bash
    python3 server.py
    ```
2.  **Start the Client**:
    ```bash
    python3 client.py
    ```

## Testing & Maintenance

- `reset_and_init.py`: A helper script to clear all data and pre-populate the system with sample polls.
- `test_registration.py`: Script to verify the registration logic and role assignment.

## License

This project is for educational purposes.
