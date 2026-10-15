#!/usr/bin/env python3
"""Quick script to list voices from database"""
from app.database import SessionLocal
from app.models.voice import Voice

db = SessionLocal()
voices = db.query(Voice).all()
for v in voices:
    print(f"ID: {v.id}")
    print(f"Name: {v.name}")
    print(f"Path: {v.reference_audio_path}")
    print("---")
db.close()
