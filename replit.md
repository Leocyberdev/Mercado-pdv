# Overview

This is a Point of Sale (PDV) system built for small to medium retail businesses. The system provides sales transaction management, product inventory control, and basic reporting capabilities. It features role-based access control with separate interfaces for cashiers and managers, supporting daily retail operations with a clean, responsive web interface.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Template Engine**: Jinja2 templates with Flask for server-side rendering
- **UI Framework**: Bootstrap 5 with dark theme for responsive design
- **JavaScript**: Vanilla JavaScript with class-based architecture for sales operations
- **Styling**: Custom CSS combined with Bootstrap components and Font Awesome icons

## Backend Architecture
- **Web Framework**: Flask with Blueprint-based route organization
- **Authentication**: Flask-Login for session management with role-based access control
- **Database ORM**: SQLAlchemy with declarative base models
- **Password Security**: Werkzeug for password hashing and verification
- **Application Structure**: Modular design separating authentication, main routes, and models

## Data Storage
- **Database**: SQLite for development with PostgreSQL support via environment configuration
- **Connection Pooling**: SQLAlchemy engine with pool recycling and pre-ping enabled
- **Schema**: Relational design with Users, Categories, Products, Sales, and SaleItems tables
- **Migrations**: Automatic table creation on application startup

## Authentication & Authorization
- **Session Management**: Flask sessions with secure secret key from environment
- **User Roles**: Two-tier system (cashier/manager) with different access levels
- **Login Protection**: Route-level authentication decorators
- **User Management**: Built-in user creation with fixture data for testing

## Key Design Patterns
- **Blueprint Pattern**: Separates authentication and main application routes
- **Factory Pattern**: Centralized app configuration and database initialization
- **Role-Based Access**: Managers access all features, cashiers limited to sales operations
- **Responsive Design**: Mobile-first approach with Bootstrap grid system

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework
- **Flask-SQLAlchemy**: Database ORM integration
- **Flask-Login**: User session and authentication management
- **Werkzeug**: WSGI utilities and security functions

## Frontend Dependencies
- **Bootstrap 5**: CSS framework with dark theme variant
- **Font Awesome 6**: Icon library for UI elements
- **CDN-hosted**: External stylesheets and fonts via CDN

## Database Support
- **SQLite**: Default local database for development
- **PostgreSQL**: Production database support via DATABASE_URL environment variable
- **SQLAlchemy**: Database abstraction layer supporting multiple backends

## Development Tools
- **Python Logging**: Built-in logging for debugging and monitoring
- **Environment Variables**: Configuration management for secrets and database URLs
- **ProxyFix**: WSGI middleware for deployment behind reverse proxies