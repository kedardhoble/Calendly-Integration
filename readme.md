README

This project implements a simple Calendly-style scheduling API using FastAPI. It provides availability checking and appointment booking for different appointment types in a medical clinic.

Running the Project

Install dependencies:

pip install fastapi uvicorn pydantic

Start the server:

uvicorn main:app --reload

API Docs:

http://localhost:8000/docs

Endpoints

1. Check Availability

GET /api/calendly/availability

Query params:

date (YYYY-MM-DD)

appointment_type (Consultation, Follow-up, Health Check)

Returns available slots based on clinic hours and existing bookings.

2. Book Appointment

POST /api/calendly/book

Example body:

{

"date": "2025-02-05",

"start_time": "10:00",

"appointment_type": "Consultation",

"patient_name": "Kedar",

"patient_email": "kedar@example.com"

}

If the slot is not already taken, the booking is confirmed.

Appointment Durations

Consultation --- 30 mins

Follow-up --- 15 mins

Health Check --- 45 mins

Clinic hours: 9:00 AM -- 5:00 PM