create database campus_food;
use campus_food;

create table users(
    id int auto_increment primary key,
    name varchar(100) not null,
    email varchar(120) not null unique,
    password_hash varchar(255) not null,
    role enum('student','staff') not null default 'student'

);

CREATE TABLE menu_items(
    id INT auto_increment primary key,
    name varchar(100) not null,
    price decimal(8,2) not null,
    is_available boolean not null default TRUe
);

create table orders(
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    status ENUM('placed','preparing','ready','collected') NOT NULL DEFAULT 'placed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)

);

CREATE TABLE order_items(
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL CHECK(quantity>0),
    unit_priice DECIMAL(8,2) NOT NULL,
    PRIMARY KEY (order_id, item_id),
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEy (item_id) REFERENCES menu_items(id)

);

