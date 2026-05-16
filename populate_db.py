
import mysql.connector
import random
from datetime import date, timedelta

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'museum'
}

def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def populate():
    conn = get_conn()
    cursor = conn.cursor()
    print("Seeding database...")

    # 1. USERS
    users = [
        (1, 'Kerem Kilinc',  'kerem@museum.com',  'hash_1'),
        (2, 'Ayse Yilmaz',   'ayse@museum.com',   'hash_2'),
        (3, 'Ali Veli',      'ali@museum.com',    'hash_3'),
        (4, 'Zeynep Arslan', 'zeynep@museum.com', 'hash_4'),
        (5, 'Murat Demir',   'murat@museum.com',  'hash_5'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Users (user_id, name, email, password) VALUES (%s,%s,%s,%s)",
        users
    )
    print(f"  Users: {cursor.rowcount} row")

    # 2. STAFF
    staff = [
        (1, 'Admin',    '555-0001'),
        (2, 'Curator',  '555-0002'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Staff (user_id, role, phone) VALUES (%s,%s,%s)",
        staff
    )
    print(f"  Staff: {cursor.rowcount} row")

    # 3. VISITORS
    visitors = [
        (3, 'Renaissance, Cubism', '2024-04-01'),
        (4, 'Baroque, Byzantine',  '2024-05-10'),
        (5, 'Modern, Roman',       '2024-06-15'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Visitors (user_id, preferences, registration_date) VALUES (%s,%s,%s)",
        visitors
    )
    print(f"  Visitors: {cursor.rowcount} row")

    # 4. ARTISTS
    artists = [
        (1, 'Leonardo da Vinci',  'Renaissance polymath and scientist.',       1452, 1519, 'Italian'),
        (2, 'Vincent van Gogh',   'Post-Impressionist master of color.',       1853, 1890, 'Dutch'),
        (3, 'Michelangelo',       'Supreme sculptor and Sistine painter.',     1475, 1564, 'Italian'),
        (4, 'Claude Monet',       'Father of the Impressionist movement.',     1840, 1926, 'French'),
        (5, 'Pablo Picasso',      'Cubism pioneer and modern art icon.',       1881, 1973, 'Spanish'),
        (6, 'Rembrandt',          'Dutch Golden Age master of light.',         1606, 1669, 'Dutch'),
        (7, 'Sandro Botticelli',  'Early Renaissance painter of myths.',       1445, 1510, 'Italian'),
        (8, 'El Greco',           'Mannerist and early Baroque visionary.',    1541, 1614, 'Greek'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Artists (artist_id, name, bio, birth_year, death_year, nationality) VALUES (%s,%s,%s,%s,%s,%s)",
        artists
    )
    print(f"  Artists: {cursor.rowcount} row")

    # 5. MOVEMENTS
    movements = [
        (1, 'Renaissance',        'Artistic and cultural rebirth of antiquity.',    '14th-17th Century'),
        (2, 'Post-Impressionism', 'Emphasis on structure, symbol and emotion.',     '19th-20th Century'),
        (3, 'Impressionism',      'Capturing light, color and fleeting moments.',   '19th Century'),
        (4, 'Cubism',             'Geometric abstraction and multiple viewpoints.',  '20th Century'),
        (5, 'Baroque',            'Drama, tension, grandeur and deep contrast.',    '17th-18th Century'),
        (6, 'Mannerism',          'Artificial elegance after Renaissance.',         '16th Century'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Movements (movement_id, name, description, era) VALUES (%s,%s,%s,%s)",
        movements
    )
    print(f"  Movements: {cursor.rowcount} row")

    # 6. ARTIST_MOVEMENT
    artist_movements = [
        (1, 1), (1, 5),
        (2, 2), (2, 3),
        (3, 1), (3, 5), (3, 6),
        (4, 3),
        (5, 4), (5, 2),
        (6, 5),
        (7, 1),
        (8, 6), (8, 5),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Artist_Movement (artist_id, movement_id) VALUES (%s,%s)",
        artist_movements
    )
    print(f"  Artist_Movement: {cursor.rowcount} row")

    # 7. TAGS
    tags = [
        (1, 'Portrait'),   (2, 'Landscape'),  (3, 'Masterpiece'),
        (4, 'Religious'),  (5, 'Mythology'),  (6, 'Still Life'),
        (7, 'Architecture'),(8, 'Abstract'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Tags (tag_id, name) VALUES (%s,%s)",
        tags
    )
    print(f"  Tags: {cursor.rowcount} row")

    # 8. VIRTUAL ROOMS
    rooms = [
        (101, 'Grand Gallery',      500, 'Main hall featuring Renaissance masterpieces.'),
        (102, 'Sunflowers Hall',    300, 'Dedicated to Van Gogh vibrant floral works.'),
        (103, 'Baroque Chamber',    200, 'Dramatic compositions from the Baroque period.'),
        (104, 'Modern Expressions', 250, 'Contemporary and modern art installations.'),
        (105, 'Sculpture Garden',   400, 'Three-dimensional works spanning centuries.'),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO VirtualRooms (room_id, room_name, capacity, description) VALUES (%s,%s,%s,%s)",
        rooms
    )
    print(f"  VirtualRooms: {cursor.rowcount} row")

    conn.commit()

    # 9. ARTIFACTS (5 sabit + 95 rastgele)
    prefixes   = ['Golden', 'Silver', 'Bronze', 'Ancient', 'Royal', 'Sacred', 'Mystic', 'Eternal']
    objects    = ['Scepter', 'Statue', 'Coin', 'Vase', 'Helmet', 'Sword', 'Mask', 'Tablet', 'Fresco', 'Relief']
    eras       = ['Hittite', 'Phrygian', 'Lydian', 'Urartian', 'Roman', 'Byzantine']
    techniques = ['Oil Painting', 'Carving', 'Casting', 'Engraving', 'Pottery', 'Sculpting']
    materials  = ['Marble', 'Bronze', 'Canvas', 'Poplar Wood', 'Gold', 'Silver', 'Clay']

    key_artifacts = [
        (500, 'Mona Lisa',           'Renaissance',       'Oil Painting', 'Poplar Wood', '77x53cm',
         'https://picsum.photos/400/300?random=500', 'The legendary smile of the Renaissance.', 1, 1),
        (501, 'Starry Night',        'Post-Impressionism','Oil Painting', 'Canvas',      '73x92cm',
         'https://picsum.photos/400/300?random=501', 'Van Gogh swirling night vision.',      2, 2),
        (502, 'David',               'Renaissance',       'Sculpting',    'Marble',       '517cm',
         'https://picsum.photos/400/300?random=502', 'Michelangelo masterpiece of Florence.', 3, 1),
        (503, 'Water Lilies',        'Impressionism',     'Oil Painting', 'Canvas',       '200x300cm',
         'https://picsum.photos/400/300?random=503', 'Monet famous series of water lilies.',  4, 2),
        (504, 'Guernica',            'Cubism',            'Oil Painting', 'Canvas',       '349x776cm',
         'https://picsum.photos/400/300?random=504', 'Picasso anti-war masterpiece.',         5, 1),
    ]
    cursor.executemany("""
        INSERT IGNORE INTO Artifacts
            (artifact_id,title,era,technique,material,dimensions,image_url,description,artist_id,staff_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, key_artifacts)

    bulk = []
    for i in range(1, 96):
        title  = f"{random.choice(prefixes)} {random.choice(objects)} #{i}"
        era    = random.choice(eras)
        tech   = random.choice(techniques)
        mat    = random.choice(materials)
        desc   = f"A {era} period {tech.lower()} artifact crafted with {mat.lower()}."
        img    = f"https://picsum.photos/400/300?random={i+10}"
        art_id = random.choice([1,2,3,4,5,6,7,8,None])
        stf_id = random.choice([1, 2])
        bulk.append((title, era, tech, mat, None, img, desc, art_id, stf_id))

    cursor.executemany("""
        INSERT INTO Artifacts (title,era,technique,material,dimensions,image_url,description,artist_id,staff_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, bulk)
    print(f"  Artifacts: {cursor.rowcount + 5} total rows")
    conn.commit()

    # 10. ARTIFACT_TAG
    artifact_tags = [
        (500, 1), (500, 3), (500, 5),
        (501, 2), (501, 3),
        (502, 3), (502, 4),
        (503, 2), (503, 6),
        (504, 8), (504, 3),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Artifact_Tag (artifact_id, tag_id) VALUES (%s,%s)",
        artifact_tags
    )
    print(f"  Artifact_Tag: {cursor.rowcount} row")

    # 11. EXHIBITIONS
    exhibitions = [
        (10, 'Eternal Classics',     'Renaissance Era',      '2024-01-15', '2024-06-30', 101, 2),
        (11, 'Italian Masters',      'Renaissance & Baroque','2024-04-01', '2024-09-15', 101, 1),
        (20, 'Modern Visions',       'Post-Impressionism',   '2024-03-01', '2024-09-01', 102, 2),
        (30, 'Baroque Grandeur',     'Baroque Period',       '2024-04-01', '2024-07-01', 103, 1),
        (40, 'Ancient Civilizations','Historical Eras',      '2024-05-01', '2024-08-31', 104, 1),
        (50, 'Sculpted Worlds',      'Sculpture & Relief',   '2024-03-15', '2024-10-01', 105, 2),
    ]
    cursor.executemany("""
        INSERT IGNORE INTO Exhibitions
            (exhibition_id,title,theme,start_date,end_date,room_id,staff_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, exhibitions)
    print(f"  Exhibitions: {cursor.rowcount} row")

    # 12. EXHIBITION_ARTIFACT
    exhibition_artifacts = [
        (10, 500, 1), (10, 502, 2), (10, 503, 3),
        (11, 500, 1), (11, 504, 2),
        (20, 501, 1), (20, 503, 2),
        (30, 504, 1),
        (40, 501, 1),
        (50, 502, 1),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Exhibition_Artifact (exhibition_id,artifact_id,display_order) VALUES (%s,%s,%s)",
        exhibition_artifacts
    )
    print(f"  Exhibition_Artifact: {cursor.rowcount} row")

    # 13. TOURS
    tours = [
        (1, 'My First Visit',        'A quick tour of the highlights.',             '2024-04-05', 3),
        (2, 'Renaissance Journey',   'Deep dive into Renaissance masterworks.',     '2024-05-20', 4),
        (3, 'Baroque & Beyond',      'From Baroque to Impressionism and beyond.',   '2024-06-10', 5),
        (4, 'Sculpture Safari',      'Exploring three-dimensional art across eras.','2024-07-01', 3),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Tours (tour_id,title,description,created_at,user_id) VALUES (%s,%s,%s,%s,%s)",
        tours
    )
    print(f"  Tours: {cursor.rowcount} row")

    # 14. TOUR_ROOM
    tour_rooms = [
        (1, 101, 1), (1, 102, 2),
        (2, 101, 1), (2, 103, 2), (2, 105, 3),
        (3, 103, 1), (3, 104, 2), (3, 102, 3),
        (4, 105, 1), (4, 101, 2),
    ]
    cursor.executemany(
        "INSERT IGNORE INTO Tour_Room (tour_id,room_id,sequence_order) VALUES (%s,%s,%s)",
        tour_rooms
    )
    print(f"  Tour_Room: {cursor.rowcount} row")

    conn.commit()
    conn.close()
    print("\nDatabase seeded successfully!")

if __name__ == '__main__':
    populate()