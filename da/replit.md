# Overview

BridgeBot is a production-ready Discord-Telegram bridge service that enables bi-directional message forwarding between Discord channels and Telegram chats. The application provides a complete hosted solution with user authentication, subscription billing through Google Pay, and an administrative dashboard for managing bridges. It's designed as a single-process FastAPI application that customers can self-host with their own Discord and Telegram bot tokens.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Application Framework
- **FastAPI**: Modern async web framework serving both the web dashboard and API endpoints
- **Single Process Design**: Runs web server and both Discord/Telegram bots in one process using asyncio
- **Template Engine**: Jinja2 for HTML templating with Tailwind CSS for responsive UI

## Bot Integration
- **Discord Bot**: Built with discord.py using commands framework with message content intents
- **Telegram Bot**: Uses python-telegram-bot with Application builder pattern
- **Bridge Manager**: In-memory bridge registry with SQLite persistence for active bridge lookup
- **Bi-directional Messaging**: Async message forwarding with file/media support between platforms

## Data Layer
- **SQLite Database**: Single-file database for bridges, logs, users, and payment requests
- **SQLAlchemy ORM**: Database abstraction with declarative models
- **No Migrations**: Simple schema with automatic table creation on startup

## Authentication & Authorization
- **Email-based Authentication**: Simple login system with password hashing using SHA256+salt
- **Session Management**: Cookie-based sessions with email storage
- **Admin Access Control**: Email whitelist configuration for dashboard access
- **User Management**: Basic user registration and profile management

## Billing System
- **Google Pay Integration**: Manual payment processing with reference IDs
- **Plan Management**: Free and Premium subscription tiers
- **Payment Tracking**: Database records for payment requests and status
- **Stripe Ready**: Infrastructure prepared for Stripe integration (currently uses Google Pay)

## Configuration Management
- **Environment Variables**: All sensitive configuration through .env file
- **Pydantic Settings**: Type-safe configuration with validation
- **Token Management**: Secure storage of Discord/Telegram bot tokens

## File Handling
- **Media Forwarding**: Support for images, documents, and attachments
- **Async Downloads**: Non-blocking file transfers between platforms
- **MIME Type Detection**: Proper content type handling for cross-platform compatibility

# External Dependencies

## Core Services
- **Discord API**: Bot token required for Discord integration via discord.py library
- **Telegram Bot API**: Bot token required for Telegram integration via python-telegram-bot library
- **Google Pay**: Manual payment processing for subscription billing

## Infrastructure
- **SQLite**: Local database storage (no external database server required)
- **FastAPI/Uvicorn**: Web server and ASGI runtime
- **HTTPX/aiohttp**: HTTP clients for external API communication

## Optional Services
- **Stripe**: Payment processing infrastructure (configured but not actively used)
- **Webhook Support**: Ready for automated payment processing via Stripe webhooks

## Development Tools
- **Python 3.11+**: Runtime requirement
- **pip**: Package management via requirements.txt
- **Environment Variables**: Configuration through .env files