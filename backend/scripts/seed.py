
from sqlalchemy import select
from app.database import SessionLocal

from app.models import (
    Building,
    Floor,
    NavigationNode,
    NavigationEdge,
    Facility,
    Asset,
    QRCheckpoint,
)


def seed_database():

    with SessionLocal() as db:
        with db.begin():

            # Prevent duplicate demo datasets
            existing = db.scalar(
                select(Building).where(
                    Building.code == "INDOOR01"
                )
            )

            if existing:
                print("Indoor demo dataset already exists.")
                return

            # --------------------------------
            # 1. CREATE BUILDING
            # --------------------------------

            building = Building(
                name="Demo Engineering Building",
                code="INDOOR01",
                description="Synthetic indoor navigation dataset"
            )

            db.add(building)
            db.flush()

            # --------------------------------
            # 2. CREATE FLOORS
            # --------------------------------

            ground = Floor(
                building_id=building.id,
                level=0,
                name="Ground Floor"
            )

            first = Floor(
                building_id=building.id,
                level=1,
                name="First Floor"
            )

            db.add_all([ground, first])
            db.flush()

            # --------------------------------
            # 3. CREATE NAVIGATION NODES
            # --------------------------------

            # key, name, type, floor_id, x, y, z
            # Coordinates are synthetic metres.

            node_data = [

                # Ground floor

                ("entrance", "Main Entrance",
                 "entrance", ground.id, 0, 0, 0),

                ("g_left", "Ground Left Corridor",
                 "corridor", ground.id, 5, 0, 0),

                ("g_middle", "Ground Middle Corridor",
                 "corridor", ground.id, 10, 0, 0),

                ("g_right", "Ground Right Corridor",
                 "corridor", ground.id, 20, 0, 0),

                ("g_end", "Ground Corridor End",
                 "corridor", ground.id, 25, 0, 0),

                ("reception", "Reception Entrance",
                 "room", ground.id, 5, 5, 0),

                ("workshop", "Workshop Entrance",
                 "room", ground.id, 25, 5, 0),

                ("g_stairs", "Ground Floor Stairs",
                 "stairs", ground.id, 10, -5, 0),

                ("g_lift", "Ground Floor Elevator",
                 "elevator", ground.id, 20, -5, 0),

                # First floor

                ("f_left", "First Left Corridor",
                 "corridor", first.id, 5, 0, 4),

                ("f_middle", "First Middle Corridor",
                 "corridor", first.id, 10, 0, 4),

                ("f_right", "First Right Corridor",
                 "corridor", first.id, 20, 0, 4),

                ("f_end", "First Corridor End",
                 "corridor", first.id, 25, 0, 4),

                ("computer_lab", "Computer Lab Entrance",
                 "room", first.id, 5, 5, 4),

                ("lecture_hall", "Lecture Hall Entrance",
                 "room", first.id, 25, 5, 4),

                ("f_stairs", "First Floor Stairs",
                 "stairs", first.id, 10, -5, 4),

                ("f_lift", "First Floor Elevator",
                 "elevator", first.id, 20, -5, 4),
            ]

            nodes = {}

            for key, name, kind, floor_id, x, y, z in node_data:

                node = NavigationNode(
                    name=name,
                    node_type=kind,
                    floor_id=floor_id,
                    x=x,
                    y=y,
                    z=z
                )

                db.add(node)
                nodes[key] = node

            db.flush()

            # --------------------------------
            # 4. CREATE NAVIGATION EDGES
            # --------------------------------

            # start, end, distance_m,
            # estimated_time_s, type, accessible

            edge_data = [

                # Ground floor connections

                ("entrance", "g_left",
                 5, 5, "corridor", True),

                ("g_left", "g_middle",
                 5, 5, "corridor", True),

                ("g_middle", "g_right",
                 10, 9, "corridor", True),

                ("g_right", "g_end",
                 5, 5, "corridor", True),

                ("g_left", "reception",
                 5, 5, "door", True),

                ("g_end", "workshop",
                 5, 5, "door", True),

                ("g_middle", "g_stairs",
                 5, 5, "corridor", True),

                ("g_right", "g_lift",
                 5, 5, "corridor", True),

                # First floor connections

                ("f_left", "f_middle",
                 5, 5, "corridor", True),

                ("f_middle", "f_right",
                 10, 9, "corridor", True),

                ("f_right", "f_end",
                 5, 5, "corridor", True),

                ("f_left", "computer_lab",
                 5, 5, "door", True),

                ("f_end", "lecture_hall",
                 5, 5, "door", True),

                ("f_middle", "f_stairs",
                 5, 5, "corridor", True),

                ("f_right", "f_lift",
                 5, 5, "corridor", True),

                # Connections between floors

                ("g_stairs", "f_stairs",
                 8, 15, "stairs", False),

                ("g_lift", "f_lift",
                 4, 30, "elevator", True),
            ]

            for start, end, distance, time, kind, accessible in edge_data:

                edge = NavigationEdge(
                    from_node_id=nodes[start].id,
                    to_node_id=nodes[end].id,
                    distance_m=distance,
                    estimated_time_s=time,
                    connection_type=kind,
                    accessible=accessible,
                    is_open=True,
                    bidirectional=True
                )

                db.add(edge)

            # --------------------------------
            # 5. CREATE FACILITIES
            # --------------------------------

            facility_data = [

                ("reception", "Reception",
                 "office", "G01", ground.id),

                ("workshop", "Engineering Workshop",
                 "workshop", "G02", ground.id),

                ("computer_lab", "Computer Laboratory",
                 "laboratory", "F01", first.id),

                ("lecture_hall", "Lecture Hall",
                 "lecture_hall", "F02", first.id),
            ]

            facilities = {}

            for key, name, kind, room_code, floor_id in facility_data:

                facility = Facility(
                    name=name,
                    facility_type=kind,
                    room_code=room_code,
                    floor_id=floor_id,
                    node_id=nodes[key].id
                )

                db.add(facility)
                facilities[key] = facility

            db.flush()

            # --------------------------------
            # 6. CREATE ASSETS
            # --------------------------------

            assets = [

                Asset(
                    name="3D Printer",
                    asset_type="physical",
                    category="Manufacturing equipment",
                    facility_id=facilities["workshop"].id
                ),

                Asset(
                    name="Digital Oscilloscope",
                    asset_type="physical",
                    category="Laboratory equipment",
                    facility_id=facilities["workshop"].id
                ),

                Asset(
                    name="Desktop Computer",
                    asset_type="physical",
                    category="Computing equipment",
                    facility_id=facilities["computer_lab"].id
                ),

                Asset(
                    name="MATLAB",
                    asset_type="digital",
                    category="Engineering software",
                    facility_id=facilities["computer_lab"].id
                ),

                Asset(
                    name="Student Handbook",
                    asset_type="digital",
                    category="Documentation",
                    description="Sample digital resource",
                    facility_id=None
                ),
            ]

            db.add_all(assets)

            # --------------------------------
            # 7. CREATE QR CHECKPOINTS
            # --------------------------------

            checkpoint_data = [

                ("entrance",
                 "INDOOR01-GF-ENT",
                 "Main Entrance"),

                ("reception",
                 "INDOOR01-GF-G01",
                 "Reception Entrance"),

                ("workshop",
                 "INDOOR01-GF-G02",
                 "Workshop Entrance"),

                ("computer_lab",
                 "INDOOR01-F1-F01",
                 "Computer Laboratory Entrance"),

                ("lecture_hall",
                 "INDOOR01-F1-F02",
                 "Lecture Hall Entrance"),
            ]

            for node_key, code, label in checkpoint_data:

                checkpoint = QRCheckpoint(
                    node_id=nodes[node_key].id,
                    code=code,
                    label=label,
                    is_active=True
                )

                db.add(checkpoint)

    print("Indoor demo dataset created successfully.")
    print("Buildings: 1")
    print("Floors: 2")
    print("Navigation nodes: 17")
    print("Navigation edges: 17")
    print("Facilities: 4")
    print("Assets: 5")
    print("QR checkpoints: 5")


if __name__ == "__main__":
    seed_database()
