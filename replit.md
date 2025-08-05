# Overview

This is a Smart Attendance System designed for college faculty members with face recognition technology. The system allows administrators to register faculty with photo capture for face authentication. Faculty members can login and mark their attendance using facial recognition during an extended time window (9:00 AM - 2:00 PM). The system automatically sends daily attendance reports via email to administrators and functions as a Progressive Web App for mobile usage.

# User Preferences

Preferred communication style: Simple, everyday language.

# Recent Updates

## August 4, 2025
- **Extended Staff Categories**: Added support for three staff categories: teaching faculty, non-teaching faculty, and laborers
- **Enhanced Registration System**: Created separate registration forms for each staff type with appropriate department/work area options
- **Staff Type Filtering**: Added staff type filtering to admin dashboard with badge-based visual categorization
- **Monthly Reports**: Implemented comprehensive monthly attendance reports with staff type summaries and color-coded attendance percentages
- **Extended Attendance Window**: System allows attendance marking from 9:00 AM to 4:00 PM IST
- **IST Timezone Display**: All timestamps now display in Indian Standard Time across all interfaces

# System Architecture

## Web Framework
- **Flask-based web application** with SQLAlchemy ORM for database operations
- **Session-based authentication** using Flask's built-in session management
- **Role-based access control** with two user types: admin and faculty
- **Template-based frontend** using Jinja2 templating with Bootstrap for responsive UI

## Database Design
- **PostgreSQL database** for production-ready storage with four main entities:
  - Users (faculty and admin accounts with role-based permissions, enhanced with branch field)
  - QR Codes (daily unique codes with date validation)
  - Attendance (tracking faculty check-ins with timestamps and confidence scores)
  - Email Logs (audit trail for sent reports)
- **Automatic table creation** on application startup with default admin user provisioning
- **Enhanced user model** with branch field for better organization and filtering

## QR Code System
- **Daily QR code generation** with 32-character random strings for security
- **Monthly bulk generation** to ensure codes are available for the entire month
- **Extended time window** allowing attendance marking from 9:00 AM to 4:00 PM IST
- **Date-specific codes** preventing reuse across different days

## Attendance Workflow
- **Enhanced face recognition** with multi-scale detection and parallel processing for 2500+ faculty
- **Advanced feature extraction** using Local Binary Patterns, HOG, regional analysis, and frequency domain features
- **Parallel matching algorithm** with thread pool execution for scalable performance
- **Optimized confidence thresholds** (75% for recognition and attendance) for reliable matching
- **Web-based QR scanner** using device camera with JavaScript QR detection as backup
- **Manual code entry fallback** for devices without camera access
- **Real-time attendance validation** checking time windows and duplicate entries
- **Status tracking** with present/absent classification and confidence scoring

## Email Automation
- **Scheduled daily reports** sent automatically at 9:45 AM IST using threading
- **SMTP integration** via Gmail servers with environment variable configuration
- **HTML-formatted reports** showing present and absent faculty lists with scan times in IST
- **Excel and PDF attachments** with detailed attendance data, color-coded present/absent status
- **Multi-recipient support** for administrative staff (nlramcharanplacement@gmail.com, 2224m1a3133@vemu.org)

## Security Features
- **Password hashing** using Werkzeug's security utilities
- **Session-based authentication** with role verification for protected routes
- **Unique QR codes** with date validation to prevent unauthorized attendance
- **Time window enforcement** limiting when attendance can be marked

## Admin Functions
- **Faculty management** with registration and user administration
- **Branch and department filtering** for organized faculty viewing (supports 2500+ faculty)
- **Enhanced faculty profiles** with photo display and face registration status
- **Attendance reporting** with daily and historical views
- **QR code generation** with manual regeneration capabilities
- **Dashboard analytics** showing attendance statistics and rates
- **Comprehensive faculty list** with last attendance tracking and filtering capabilities

# External Dependencies

## Email Service
- **Gmail SMTP** servers for sending attendance reports
- **Environment variables** for email credentials (SMTP_EMAIL, SMTP_PASSWORD)
- **Configurable recipient lists** for administrative notifications

## Frontend Libraries
- **Bootstrap CSS framework** via CDN for responsive design
- **Font Awesome icons** for enhanced UI elements
- **jsQR library** for client-side QR code scanning functionality

## Python Packages
- **Flask** web framework with SQLAlchemy for database operations
- **Werkzeug** for password hashing and security utilities
- **OpenCV** for advanced computer vision and face detection
- **scikit-learn** for machine learning algorithms and similarity metrics
- **NumPy** for numerical computations and array operations
- **Schedule library** for automated task scheduling with IST timezone support
- **smtplib** for email delivery functionality
- **openpyxl** for Excel file generation with styled attendance reports
- **reportlab** for PDF generation with formatted attendance tables

## Development Tools
- **Environment-based configuration** for database URLs and email settings
- **Debug mode** enabled for development with detailed error logging
- **Static file serving** for CSS and JavaScript assets