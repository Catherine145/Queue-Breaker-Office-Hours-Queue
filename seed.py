import sys

from web_app.app import create_app
from web_app.extensions import db
from web_app.models import OfficeHoursSession
from web_app.seed_data import seed_demo_data


def main():
    app = create_app()

    with app.app_context():
        if OfficeHoursSession.query.count() and "--reset" not in sys.argv:
            print("The database already has sessions.")
            print("Run 'python seed.py --reset' if you want to replace the demo data.")
            return

        if "--reset" in sys.argv:
            db.drop_all()
            db.create_all()

        current = seed_demo_data()
        print("Demo data added.")
        print(f"Student page:   /session/{current.id}")
        print(f"Instructor page: /session/{current.id}/instructor")


if __name__ == "__main__":
    main()
