import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.db.database import SessionLocal, engine
from app.models.models import Base, HCP

Base.metadata.create_all(bind=engine)

SAMPLE_HCPS = [
    {
        "name": "Dr. Priya Sharma",
        "specialty": "Cardiology",
        "institution": "Apollo Hospital Delhi",
        "email": "priya.sharma@apollodelhi.com",
        "phone": "+91-9876543210",
        "territory": "North Delhi",
        "npi_number": "1234567890",
    },
    {
        "name": "Dr. Rajesh Patel",
        "specialty": "Oncology",
        "institution": "Tata Memorial Hospital",
        "email": "r.patel@tatamemorial.org",
        "phone": "+91-9823456789",
        "territory": "Mumbai Central",
        "npi_number": "2345678901",
    },
    {
        "name": "Dr. Ananya Krishnan",
        "specialty": "Neurology",
        "institution": "NIMHANS Bangalore",
        "email": "a.krishnan@nimhans.ac.in",
        "phone": "+91-9845678901",
        "territory": "Bangalore South",
        "npi_number": "3456789012",
    },
    {
        "name": "Dr. Vikram Mehta",
        "specialty": "Endocrinology",
        "institution": "Fortis Hospital Gurgaon",
        "email": "v.mehta@fortishealthcare.com",
        "phone": "+91-9867890123",
        "territory": "Gurgaon",
        "npi_number": "4567890123",
    },
    {
        "name": "Dr. Sunita Reddy",
        "specialty": "Rheumatology",
        "institution": "Hyderabad Medical Centre",
        "email": "s.reddy@hmc.co.in",
        "phone": "+91-9890123456",
        "territory": "Hyderabad",
        "npi_number": "5678901234",
    },
    {
        "name": "Dr. Arun Nair",
        "specialty": "Pulmonology",
        "institution": "Amrita Institute of Medical Sciences",
        "email": "arun.nair@aims.amrita.edu",
        "phone": "+91-9912345678",
        "territory": "Kerala",
        "npi_number": "6789012345",
    },
    {
        "name": "Dr. Meenakshi Iyer",
        "specialty": "Gastroenterology",
        "institution": "AIIMS New Delhi",
        "email": "m.iyer@aiims.edu",
        "phone": "+91-9934567890",
        "territory": "Central Delhi",
        "npi_number": "7890123456",
    },
    {
        "name": "Dr. Sameer Khan",
        "specialty": "Nephrology",
        "institution": "Max Super Speciality Hospital",
        "email": "s.khan@maxhealthcare.in",
        "phone": "+91-9956789012",
        "territory": "East Delhi",
        "npi_number": "8901234567",
    },
    {
        "name": "Dr. Deepa Venkataraman",
        "specialty": "Hematology",
        "institution": "Christian Medical College Vellore",
        "email": "d.venkat@cmcvellore.ac.in",
        "phone": "+91-9978901234",
        "territory": "Tamil Nadu",
        "npi_number": "9012345678",
    },
    {
        "name": "Dr. Harish Gupta",
        "specialty": "Dermatology",
        "institution": "Medanta The Medicity",
        "email": "h.gupta@medanta.org",
        "phone": "+91-9901234567",
        "territory": "Haryana",
        "npi_number": "0123456789",
    },
]


def seed():
    db = SessionLocal()
    try:
        existing = db.query(HCP).count()
        if existing > 0:
            print(f"Database already has {existing} HCP(s). Skipping seed.")
            return

        for data in SAMPLE_HCPS:
            hcp = HCP(**data)
            db.add(hcp)

        db.commit()
        print(f"Successfully seeded {len(SAMPLE_HCPS)} HCPs into the database.")
        for data in SAMPLE_HCPS:
            print(f"  + {data['name']} - {data['specialty']} @ {data['institution']}")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
