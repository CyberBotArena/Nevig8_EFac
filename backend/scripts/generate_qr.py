
from pathlib import Path

import qrcode

from sqlalchemy import select

from app.database import SessionLocal
from app.models import QRCheckpoint


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "generated_qr"


def generate_qr_codes():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with SessionLocal() as db:

        statement = (
            select(QRCheckpoint)
            .where(QRCheckpoint.is_active.is_(True))
            .order_by(QRCheckpoint.code)
        )

        checkpoints = db.scalars(statement).all()

        for checkpoint in checkpoints:

            qr = qrcode.QRCode(
                version=None,
                error_correction=(
                    qrcode.constants.ERROR_CORRECT_M
                ),
                box_size=12,
                border=4
            )

            qr.add_data(checkpoint.code)

            qr.make(fit=True)

            image = qr.make_image(
                fill_color="black",
                back_color="white"
            )

            file_path = (
                OUTPUT_DIR /
                f"checkpoint_{checkpoint.id}.png"
            )

            image.save(file_path)

            print(
                f"Generated: {checkpoint.code} "
                f"-> {file_path.name}"
            )

        print(
            f"\nTotal QR codes generated: "
            f"{len(checkpoints)}"
        )

        print(f"Saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    generate_qr_codes()
