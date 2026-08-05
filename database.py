def build_database():
    return build_schema()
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
def add_encounter(patient_id, complaints, symptoms, voice_audio_path=None):
    """
    Adds a new visit/contact for a given patient.
    Automatically generates a new 'recordnr' (encounter_id).
    If voice_audio_path is provided, it simulates the transcription/translation process.
    """
    transcribed_text = None
    
    # --- VOICE PROCESSING PLACEHOLDER (Blaan/Cebuano -> English) ---
    if voice_audio_path and os.path.exists(voice_audio_path):
        print(f"🎤 Processing voice file: {voice_audio_path}")
        
        # TODO: In your final project, integrate Whisper here (from your other branch).
        # 1. Whisper transcribes Blaan/Cebuano audio to text (Cebuano script).
        # 2. Use Google Translate / LibreTranslate to convert Cebuano -> English.
        # For this exercise, we just store a placeholder.
        transcribed_text = "[PLACEHOLDER: Translated English text from Blaan/Cebuano]"
        
        # --- FIX I/O ERROR: If file exists but is corrupted, handle it ---
        try:
            with open(voice_audio_path, 'rb') as f:
                # Just check if we can read the first byte (validates file access)
                f.read(1)
            print("   ✅ Audio file is readable.")
        except Exception as e:
            print(f"   ❌ Error reading audio file: {e}")
            transcribed_text = "[ERROR: Could not read audio file]"
    else:
        if voice_audio_path:
            print(f"⚠️ Warning: Audio file not found at '{voice_audio_path}'")
    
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

# ---------------------- CLI ENTRYPOINT ----------------------
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Patient clinic DB helper: build DB, add patients/encounters, simulate, and view history."
    )
    subparsers = parser.add_subparsers(dest='cmd')

    subparsers.add_parser('build', help='Create database schema')

    p_add = subparsers.add_parser('add-patient', help='Add or find a patient')
    p_add.add_argument('--first-name', required=True)
    p_add.add_argument('--last-name', required=True)
    p_add.add_argument('--address', default=None)
    p_add.add_argument('--phone', default=None)

    p_enc = subparsers.add_parser('add-encounter', help='Add an encounter for an existing patient')
    p_enc.add_argument('--patient-id', type=int, required=True)
    p_enc.add_argument('--complaints', required=True)
    p_enc.add_argument('--symptoms', required=True)
    p_enc.add_argument('--voice-audio-path', default=None)

    subparsers.add_parser('simulate', help='Run the example simulation (same as before)')

    p_view = subparsers.add_parser('view-history', help='Show all encounters for a patient')
    p_view.add_argument('--patient-id', type=int, required=True)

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
        print(pid)
    elif args.cmd == 'add-encounter':
        enc_id = add_encounter(
            patient_id=args.patient_id,
            complaints=args.complaints,
            symptoms=args.symptoms,
            voice_audio_path=args.voice_audio_path
        )
        print(enc_id)
    elif args.cmd == 'simulate':
        # Reuse the original simulation for convenience
        build_schema()
        print("\n--- SIMULATING DAILY PATIENT INTAKE ---")
        p_id_1 = find_or_create_patient(
            first_name="Maria",
            last_name="Santos",
            address="Barangay 5, General Santos",
            phone="09181234567"
        )
        add_encounter(
            patient_id=p_id_1,
            complaints="Sakit sa ulo ug hilanat",
            symptoms="Temperature 38.2C, pale conjunctiva",
            voice_audio_path=os.path.join(VOICE_DIR, "maria_visit1.wav")
        )
        add_encounter(
            patient_id=p_id_1,
            complaints="Nagkurog ang tiyan",
            symptoms="Abdominal tenderness, nausea",
            voice_audio_path=os.path.join(VOICE_DIR, "maria_visit2.wav")
        )
        view_patient_history(p_id_1)
    elif args.cmd == 'view-history':
        view_patient_history(args.patient_id)
    else:
        parser.print_help()