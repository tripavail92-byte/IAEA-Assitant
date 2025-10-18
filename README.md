# IAEA Engineering Assistant - Phase 1

Intelligent Engineering Assistant for Nuclear Engineering & Compliance Platform

## Overview

This is a cloud-based Python prototype of the Intelligent Engineering Assistant — the reasoning core of the IAEA-aligned nuclear engineering platform. The system analyzes process and design inputs and provides equipment recommendations with standards compliance mapping.

## Features

- **Equipment Type Determination**: Analyzes process parameters to recommend suitable equipment types (centrifugal, PD, diaphragm, etc.)
- **Equipment Validation**: Validates user-specified equipment selections against requirements
- **Standards Mapping**: Maps equipment to IAEA/ASME/RCC-E/ISO standards with applicable clauses, material recommendations, and qualification tests
- **AI-Powered Reasoning**: Uses OpenAI GPT-4 for intelligent engineering analysis and reasoning
- **Structured Output**: Generates both structured JSON and human-readable summaries

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API Key

### Installation

1. **Clone and setup**:
   ```bash
   git clone https://github.com/sraza8887-png/iaea.git
   cd iaea
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**:
   ```bash
   cp env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

4. **Run the application**:
   ```bash
   python run.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

### Equipment Analysis
- `POST /api/v1/equipment/determine-type` - Determine suitable equipment type
- `POST /api/v1/equipment/validate` - Validate equipment selection
- `POST /api/v1/equipment/analyze` - Complete engineering analysis

### Standards
- `POST /api/v1/standards/search` - Search applicable standards
- `GET /api/v1/standards/{organization}` - Get standards by organization

### Validation
- `POST /api/v1/validation/process-parameters` - Validate process parameters

## Example Usage

```json
POST /api/v1/equipment/determine-type
{
  "process_parameters": {
    "flow_rate_min": 1000,
    "flow_rate_max": 5000,
    "pressure_min": 10,
    "pressure_max": 50,
    "temperature_min": 20,
    "temperature_max": 120,
    "medium": "coolant",
    "safety_class": "Class 1"
  }
}
```

## Project Structure

```
app/
├── api/           # FastAPI routes
├── core/          # Configuration and database
├── models/        # Database and Pydantic models
├── services/      # Business logic services
└── utils/         # Utility functions
```

## Technology Stack

- **Framework**: FastAPI + Pydantic + Uvicorn
- **Database**: SQLite (with SQLAlchemy)
- **AI**: OpenAI GPT-4 via LangChain
- **Standards**: Semantic search with ChromaDB/FAISS support
