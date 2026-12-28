-- POSTGRESQL schema to set up tables

DROP TABLE IF EXISTS creator;
DROP TABLE IF EXISTS project;
DROP TABLE IF EXISTS post;
DROP TABLE IF EXISTS project_image;
DROP TABLE IF EXISTS post_image;

CREATE TABLE creator(
    id SERIAL NOT NULL UNIQUE PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE project(
    id SERIAL NOT NULL UNIQUE PRIMARY KEY,
    author_id INT NOT NULL,
    project_name VARCHAR(255) NOT NULL,
    project_description TEXT,
    FOREIGN KEY (author_id) REFERENCES creator(id) ON DELETE CASCADE 
);

CREATE TABLE post(
    id SERIAL NOT NULL UNIQUE PRIMARY KEY,
    author_id INT NOT NULL,
    created TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    title VARCHAR(255) NOT NULL,
    body TEXT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES creator(id) ON DELETE CASCADE
);

-- Image Tables
CREATE TABLE project_image(
    id SERIAL NOT NULL UNIQUE PRIMARY KEY,
    project_id INT NOT NULL,
    project_image_filename TEXT NOT NULL,
    project_image_caption TEXT,
    is_cover BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE
);

CREATE TABLE post_image(
    id SERIAL NOT NULL UNIQUE PRIMARY KEY,
    post_id INT NOT NULL,
    post_image_filename TEXT NOT NULL,
    post_image_caption TEXT,
    is_cover BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (post_id) REFERENCES post(id) ON DELETE CASCADE
);