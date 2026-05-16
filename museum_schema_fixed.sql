
DROP DATABASE IF EXISTS museum;
CREATE DATABASE museum CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE museum;

CREATE TABLE Users (
    user_id  INT PRIMARY KEY AUTO_INCREMENT,
    name     VARCHAR(100) NOT NULL,
    email    VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE Staff (
    user_id INT PRIMARY KEY,
    role    VARCHAR(50),
    phone   VARCHAR(20),
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE Visitors (
    user_id           INT PRIMARY KEY,
    preferences       TEXT,
    registration_date DATE,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE Artists (
    artist_id   INT PRIMARY KEY AUTO_INCREMENT,
    name        VARCHAR(100) NOT NULL,
    bio         TEXT,
    birth_year  INT,
    death_year  INT,
    nationality VARCHAR(50)
);

CREATE TABLE Movements (
    movement_id INT PRIMARY KEY AUTO_INCREMENT,
    name        VARCHAR(100) NOT NULL,
    description TEXT,
    era         VARCHAR(50)
);

CREATE TABLE Artist_Movement (
    artist_id   INT NOT NULL,
    movement_id INT NOT NULL,
    PRIMARY KEY (artist_id, movement_id),
    FOREIGN KEY (artist_id)   REFERENCES Artists(artist_id)    ON DELETE CASCADE,
    FOREIGN KEY (movement_id) REFERENCES Movements(movement_id) ON DELETE CASCADE
);

CREATE TABLE Tags (
    tag_id INT PRIMARY KEY AUTO_INCREMENT,
    name   VARCHAR(50) NOT NULL
);

CREATE TABLE VirtualRooms (
    room_id     INT PRIMARY KEY AUTO_INCREMENT,
    room_name   VARCHAR(100) NOT NULL,
    capacity    INT,
    description TEXT
);

CREATE TABLE Artifacts (
    artifact_id INT PRIMARY KEY AUTO_INCREMENT,
    title       VARCHAR(150) NOT NULL,
    era         VARCHAR(50),
    technique   VARCHAR(100),
    material    VARCHAR(100),
    dimensions  VARCHAR(50),
    image_url   VARCHAR(255),
    description TEXT,
    artist_id   INT,
    staff_id    INT,
    FOREIGN KEY (artist_id) REFERENCES Artists(artist_id) ON DELETE SET NULL,
    FOREIGN KEY (staff_id)  REFERENCES Staff(user_id)     ON DELETE SET NULL
);

CREATE TABLE Artifact_Tag (
    artifact_id INT NOT NULL,
    tag_id      INT NOT NULL,
    PRIMARY KEY (artifact_id, tag_id),
    FOREIGN KEY (artifact_id) REFERENCES Artifacts(artifact_id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)      REFERENCES Tags(tag_id)           ON DELETE CASCADE
);

CREATE TABLE Exhibitions (
    exhibition_id INT PRIMARY KEY AUTO_INCREMENT,
    title         VARCHAR(150) NOT NULL,
    theme         VARCHAR(100),
    start_date    DATE NOT NULL,
    end_date      DATE NOT NULL,
    room_id       INT NOT NULL,
    staff_id      INT NOT NULL,
    FOREIGN KEY (room_id)  REFERENCES VirtualRooms(room_id) ON DELETE RESTRICT,
    FOREIGN KEY (staff_id) REFERENCES Staff(user_id)        ON DELETE RESTRICT
);

CREATE TABLE Exhibition_Artifact (
    exhibition_id INT NOT NULL,
    artifact_id   INT NOT NULL,
    display_order INT,
    PRIMARY KEY (exhibition_id, artifact_id),
    FOREIGN KEY (exhibition_id) REFERENCES Exhibitions(exhibition_id) ON DELETE CASCADE,
    FOREIGN KEY (artifact_id)   REFERENCES Artifacts(artifact_id)     ON DELETE CASCADE
);

CREATE TABLE Tours (
    tour_id     INT PRIMARY KEY AUTO_INCREMENT,
    title       VARCHAR(150) NOT NULL,
    description TEXT,
    created_at  DATE,
    user_id     INT,
    FOREIGN KEY (user_id) REFERENCES Visitors(user_id) ON DELETE CASCADE
);

CREATE TABLE Tour_Room (
    tour_id        INT NOT NULL,
    room_id        INT NOT NULL,
    sequence_order INT NOT NULL,
    PRIMARY KEY (tour_id, room_id),
    FOREIGN KEY (tour_id) REFERENCES Tours(tour_id)        ON DELETE CASCADE,
    FOREIGN KEY (room_id) REFERENCES VirtualRooms(room_id) ON DELETE CASCADE
);
