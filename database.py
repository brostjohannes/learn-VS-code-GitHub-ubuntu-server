import sqlite3
import os
from datetime import datetime

# --- CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "patient_clinic.db")
VOICE_DIR = os.path.join(BASE_DIR, "voice_notes")

# --- FIX I/O ERRORS: Create folders if missing ---
os.makedirs(VOICE_DIR, exist_ok=True)

# --- CONNECTION HELPER (WAL mode to avoid locks) ---
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.row_factory = sqlite3.Row  # Allows using column names like row['patient_id']
    return conn

# --- BUILD THE DATABASE (Two tables for normalization) ---
def build_schema():
    conn = get_conn()
    c = conn.cursor()
    
    # 1. Patients table (stores permanent info)
    c.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,  -- This is your "IDnr"
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. Encounters table (stores every daily contact)
    c.execute('''
        CREATE TABLE IF NOT EXISTS encounters (
            encounter_id INTEGER PRIMARY KEY AUTOINCREMENT, -- This is your "recordnr"
            patient_id INTEGER NOT NULL,
            visit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            complaints TEXT,
            symptoms TEXT,
            voice_file_path TEXT,          -- Path to the original .wav/.mp3
            transcribed_text_english TEXT, -- Translated Blaan/Cebuano -> English
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ Database built successfully at: {DB_PATH}")
    print("   - Table 'patients' (IDnr) and 'encounters' (recordnr) created.")

# --- WRAPPER for build_database (so your old calls still work) ---
def build_database():
    return build_schema()

# --- LOGIC 1: Find existing patient by name+phone, or create a new one (NEW IDnr) ---
def find_or_create_patient(first_name, last_name, address=None, phone=None):
    """
    Checks if a patient with the exact first_name, last_name, and phone exists.
    If YES: returns their existing patient_id (IDnr).
    If NO: creates a new patient and returns the new patient_id (NEW IDnr).
    """
    conn = get_conn()
    c = conn.cursor()
    
    # Check for duplicates (using phone as unique identifier alongside name)
    c.execute('''
        SELECT patient_id FROM patients 
        WHERE first_name = ? AND last_name = ? AND phone = ?
    ''', (first_name, last_name, phone))
    
    row = c.fetchone()
    if row:
        patient_id = row['patient_id']
        print(f"🔍 Existing patient found. IDnr: {patient_id}")
        conn.close()
        return patient_id
    
    # Insert new patient (generates a NEW IDnr automatically)
    c.execute('''
        INSERT INTO patients (first_name, last_name, address, phone)
        VALUES (?, ?, ?, ?)
    ''', (first_name, last_name, address, phone))
    
    patient_id = c.lastrowid
    conn.commit()
    conn.close()
    print(f"🆕 New patient created. NEW IDnr: {patient_id}")
    return patient_id

# --- LOGIC 2: Add a daily contact (generates a NEW recordnr automatically) ---
def add_encounter(patient_id, complaints, symptoms, voice_audio_path=None, transcribed_text=None):
    """
    Adds a new visit/contact for a given patient.
    Generates a new 'recordnr' (encounter_id).
    If transcribed_text is provided (from Whisper), it stores it.
    Otherwise, it checks the audio file and stores a placeholder.
    """
    # If no transcribed text was passed, but an audio file exists, set a placeholder
    if transcribed_text is None and voice_audio_path and os.path.exists(voice_audio_path):
        transcribed_text = "[PLACEHOLDER: Use intake_test.py to transcribe]"
        
        # Check if the file is readable (I/O error fix)
        try:
            with open(voice_audio_path, 'rb') as f:
                f.read(1)
            print(f"🎤 Audio file is readable: {voice_audio_path}")
        except Exception as e:
            print(f"❌ Error reading audio file: {e}")
            transcribed_text = "[ERROR: Could not read audio file]"
    
    # Insert the encounter (this generates a NEW recordnr)
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        INSERT INTO encounters 
        (patient_id, complaints, symptoms, voice_file_path, transcribed_text_english)
        VALUES (?, ?, ?, ?, ?)
    ''', (patient_id, complaints, symptoms, voice_audio_path, transcribed_text))
    
    encounter_id = c.lastrowid  # This is your "recordnr"
    conn.commit()
    conn.close()
    
    print(f"📋 New encounter saved. Recordnr: {encounter_id} (for Patient IDnr: {patient_id})")
    return encounter_id

# --- HELPER: View all encounters for a patient ---
def view_patient_history(patient_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT * FROM encounters WHERE patient_id = ? ORDER BY visit_date DESC
    ''', (patient_id,))
    rows = c.fetchall()
    conn.close()
    
    if not rows:
        print(f"📭 No encounters found for Patient IDnr: {patient_id}")
        return
    
    print(f"\n📋 History for Patient IDnr: {patient_id}")
    for row in rows:
        print(f"  Recordnr: {row['encounter_id']} | Date: {row['visit_date']}")
        print(f"    Complaints: {row['complaints']}")
        print(f"    Symptoms: {row['symptoms']}")
        print(f"    Translation: {row['transcribed_text_english']}\n")

# ---------------------- COMMAND LINE INTERFACE (TESTING) ----------------------
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Patient clinic DB helper: build, add patients, add encounters, view history."
    )
    subparsers = parser.add_subparsers(dest='cmd', required=True)

    # 1. Build command
    subparsers.add_parser('build', help='Create the database schema (tables).')

    # 2. Add patient command
    p_add = subparsers.add_parser('add-patient', help='Add or find a patient by name and phone')
    p_add.add_argument('--first-name', required=True)
    p_add.add_argument('--last-name', required=True)
    p_add.add_argument('--address', default=None)
    p_add.add_argument('--phone', required=True)

    # 3. Add encounter command
    p_enc = subparsers.add_parser('add-encounter', help='Add an encounter (visit) for a patient')
    p_enc.add_argument('--patient-id', type=int, required=True)
    p_enc.add_argument('--complaints', required=True)
    p_enc.add_argument('--symptoms', required=True)
    p_enc.add_argument('--voice-audio-path', default=None)

    # 4. View history command
    p_view = subparsers.add_parser('view-history', help='Show all encounters for a patient')
    p_view.add_argument('--patient-id', type=int, required=True)

    # 5. Simulate command (for quick demo)
    subparsers.add_parser('simulate', help='Run the example simulation (Maria Santos)')

    args = parser.parse_args()

    if args.cmd == 'build':
        build_schema()

    elif args.cmd == 'add-patient':
        pid = find_or_create_patient(
            first_name=args.first_name,
            last_name=args.last_name,
            address=args.address,
            phone=args.phone
        )
        print(f"Patient IDnr: {pid}")

    elif args.cmd == 'add-encounter':
        add_encounter(
            patient_id=args.patient_id,
            complaints=args.complaints,
            symptoms=args.symptoms,
            voice_audio_path=args.voice_audio_path
        )

    elif args.cmd == 'view-history':
        view_patient_history(args.patient_id)

    elif args.cmd == 'simulate':
        build_schema()
        print("\n--- SIMULATING DAILY PATIENT INTAKE ---")
        p_id = find_or_create_patient(
            first_name="Maria",
            last_name="Santos",
            address="Barangay 5, General Santos",
            phone="09181234567"
        )
        add_encounter(
            patient_id=p_id,
            complaints="Sakit sa ulo ug hilanat",
            symptoms="Temperature 38.2C, pale conjunctiva",
            voice_audio_path=os.path.join(VOICE_DIR, "maria_visit1.wav")
        )
        add_encounter(
            patient_id=p_id,
            complaints="Nagkurog ang tiyan",
            symptoms="Abdominal tenderness, nausea",
            voice_audio_path=os.path.join(VOICE_DIR, "maria_visit2.wav")
        )
        view_patient_history(p_id)

    else:
        parser.print_help()