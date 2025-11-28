from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, timedelta, time
from typing import List

app = FastAPI()

# ------------------------------------------
# Appointment Types and Durations
# ------------------------------------------
APPOINTMENT_TYPES = {
    "Consultation": 30,
    "Follow-up": 15,
    "Health Check": 45
}

# ------------------------------------------
# In-memory bookings storage
# ------------------------------------------
bookings = []


# ------------------------------------------
# Pydantic Models
# ------------------------------------------
class AvailabilityRequest(BaseModel):
    date: str
    appointment_type: str


class BookingRequest(BaseModel):
    date: str
    start_time: str
    appointment_type: str
    patient_name: str
    patient_email: str


# ------------------------------------------
# Helper Functions
# ------------------------------------------
def generate_slots(date: datetime, duration: int):
    start = datetime.combine(date, time(9, 0))
    end = datetime.combine(date, time(17, 0))

    slots = []
    current = start

    while current + timedelta(minutes=duration) <= end:
        slots.append({
            "start_time": current.strftime("%H:%M"),
            "end_time": (current + timedelta(minutes=duration)).strftime("%H:%M")
        })
        current += timedelta(minutes=duration)

    return slots


def is_conflicting(slot_start, slot_end, b_start, b_end):
    return not (slot_end <= b_start or slot_start >= b_end)


# ------------------------------------------
# GET Availability
# ------------------------------------------
@app.get("/api/calendly/availability")
def get_availability(date: str, appointment_type: str):
    if appointment_type not in APPOINTMENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid appointment type")

    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format (YYYY-MM-DD)")

    duration = APPOINTMENT_TYPES[appointment_type]
    slots = generate_slots(date_obj, duration)

    # Filter out booked slots
    for b in bookings:
        if b["date"] != date:
            continue

        b_start = datetime.strptime(f"{date} {b['start_time']}", "%Y-%m-%d %H:%M")
        b_end = datetime.strptime(f"{date} {b['end_time']}", "%Y-%m-%d %H:%M")

        slots = [
            s for s in slots
            if not is_conflicting(
                datetime.strptime(f"{date} {s['start_time']}", "%Y-%m-%d %H:%M"),
                datetime.strptime(f"{date} {s['end_time']}", "%Y-%m-%d %H:%M"),
                b_start,
                b_end
            )
        ]

    return {
        "date": date,
        "appointment_type": appointment_type,
        "availability": slots
    }


# ------------------------------------------
# POST Booking
# ------------------------------------------
@app.post("/api/calendly/book")
def book_slot(req: BookingRequest):
    if req.appointment_type not in APPOINTMENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid appointment type")

    duration = APPOINTMENT_TYPES[req.appointment_type]

    # Construct slot times
    start = datetime.strptime(f"{req.date} {req.start_time}", "%Y-%m-%d %H:%M")
    end = start + timedelta(minutes=duration)

    # Check conflicts
    for b in bookings:
        if b["date"] == req.date:
            b_start = datetime.strptime(f"{req.date} {b['start_time']}", "%Y-%m-%d %H:%M")
            b_end = datetime.strptime(f"{req.date} {b['end_time']}", "%Y-%m-%d %H:%M")

            if is_conflicting(start, end, b_start, b_end):
                raise HTTPException(status_code=409, detail="Slot already booked")

    # Save booking
    new_booking = {
        "date": req.date,
        "start_time": req.start_time,
        "end_time": end.strftime("%H:%M"),
        "appointment_type": req.appointment_type,
        "patient": {
            "name": req.patient_name,
            "email": req.patient_email,
        }
    }

    bookings.append(new_booking)

    return {"status": "confirmed", "booking": new_booking}
