# Upkeep

Upkeep is a full-stack web application for keeping track of personal assets and their maintenance. I built it to help people manage things they own, whether that's a vehicle, lawn mower, power tool, or household appliance.

Users can add assets, track maintenance tasks, record expenses, and generate maintenance recommendations based on the type of equipment they own and how they use it.

## Features

- User registration, login, and logout
- Create, edit, view, and delete assets
- Create and manage maintenance tasks
- Track maintenance costs and completion dates
- Generate maintenance recommendations using the OpenAI API
- Review, edit, approve, or dismiss generated recommendations
- Dashboard showing upcoming, overdue, and completed maintenance
- Responsive layout for desktop and mobile

## Tech Stack

Frontend:

- React
- JavaScript
- React Router
- Vite
- CSS
- Lucide React

Backend:

- Python
- Flask
- SQLAlchemy
- Flask-Migrate
- Flask-Bcrypt
- SQLite
- OpenAI API

Testing:

- pytest
- Node.js test runner
- ESLint
- Chrome Developer Tools

## Database

The database consists of three models: User, Asset, and MaintenanceRecord.

A user can have multiple assets, and each asset can have multiple maintenance records. Maintenance records can be created manually or generated through the OpenAI API.

Each user can only access their own assets and maintenance records. Passwords are hashed using bcrypt, and authentication is handled through Flask sessions.

## AI Integration

The application sends relevant asset information and existing maintenance records to the OpenAI API. The generated recommendations are validated and saved to the database as pending maintenance records.

Users can review and edit recommendations before approving them. Approved recommendations become scheduled maintenance tasks.

Recommendations should always be checked against the manufacturer's maintenance guidelines.

## Installation

Clone the repository:

    git clone https://github.com/esmechant26/upkeep.git
    cd upkeep

Backend setup:

    cd server
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

Create an environment file:

    cp .env.example .env

Generate a secret key:

    python -c "import secrets; print(secrets.token_hex(32))"

Add your secret key and OpenAI API key to the .env file:

    SECRET_KEY=your_secret_key
    OPENAI_API_KEY=your_api_key
    OPENAI_MODEL=gpt-4.1-mini

Initialize the database and start the server:

    python -m flask --app app db upgrade
    python app.py

The backend runs on http://localhost:5555.

Frontend setup:

Open a second terminal from the project root.

    cd client
    npm install
    npm run dev

Open http://localhost:5173 in your browser.

## Testing

Backend tests:

    cd server
    source .venv/bin/activate
    python -m pytest -q

Frontend tests:

    cd client
    npm run test
    npm run lint
    npm run build

The backend tests cover authentication, resource ownership, database relationships, CRUD operations, validation, and AI integration. AI requests are mocked during automated testing.

## Project Structure

    upkeep/
        client/
            src/
                components/
                context/
                hooks/
                pages/
                services/
                utils/
            tests/
        server/
            migrations/
            routes/
            services/
            tests/
            utils/
            app.py
            config.py
            models.py
            requirements.txt

I used custom React hooks to separate data fetching, form handling, authentication, and resource management from the UI components. On the backend, I separated routes, validation, database models, and API services to keep the code organized and reusable.

## Future Improvements

- Automatic recurring maintenance tasks
- Maintenance reminders
- Asset photos
- Receipt and warranty storage
- Mileage and equipment usage tracking
- Manufacturer manual integration
- Production deployment and additional security controls

## Author

Esme Chant
